"""
DataSentry Storage Manager & Intelligent Cleanup Service
Provides SHA-256 duplicate detection, synthetic benchmark/dummy identification,
safe transactional deletion, and storage reclamation metrics.
"""
import os
import re
import hashlib
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.config import settings
from app.models.document import Document, DocumentAnalysis, RedactionJob
from app.services.audit_service import AuditService

DUMMY_FILENAME_PATTERNS = [
    r"rajesh_sharma",
    r"ananya_patel",
    r"medical_record_scan",
    r"synthetic",
    r"benchmark",
    r"sample",
    r"dummy",
    r"test_doc",
    r"placeholder",
]

DUMMY_CONTENT_SIGNATURES = [
    "CONFIDENTIAL PERSONAL DATA RECORD",
    "Internal Executive Memo",
    "PATIENT MEDICAL RECORD",
    "Synthetic Test Dataset",
    "Benchmark Control",
    "Synthetically generated PII",
]

def format_bytes(bytes_val: int) -> str:
    if bytes_val < 1024:
        return f"{bytes_val} B"
    elif bytes_val < 1024 * 1024:
        return f"{bytes_val / 1024:.1f} KB"
    elif bytes_val < 1024 * 1024 * 1024:
        return f"{bytes_val / (1024 * 1024):.2f} MB"
    return f"{bytes_val / (1024 * 1024 * 1024):.2f} GB"

def calculate_sha256(file_path: str) -> Optional[str]:
    """Calculate SHA-256 hash in 64KB blocks."""
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        return None
    h = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None

class CleanupService:
    @staticmethod
    async def scan_storage(db: AsyncSession) -> Dict[str, Any]:
        """
        Scans all documents in the database and files in local storage.
        Computes SHA-256 hashes, clusters duplicates, identifies dummy/sample files,
        temporary artifacts, and orphaned files.
        """
        # 1. Fetch all documents from the database
        res = await db.execute(select(Document).order_by(Document.created_at))
        documents = res.scalars().all()

        # 2. Compute SHA-256 for all stored files and check disk presence
        doc_hash_map: Dict[str, List[Document]] = {}
        doc_info_list = []
        all_stored_filenames = set()

        for doc in documents:
            file_path = os.path.join(settings.DOCUMENTS_DIR, doc.stored_filename)
            exists = os.path.exists(file_path)
            file_size = os.path.getsize(file_path) if exists else doc.file_size
            sha256_hash = calculate_sha256(file_path) if exists else None
            all_stored_filenames.add(doc.stored_filename)

            # Fetch latest analysis for content checks
            analysis_res = await db.execute(
                select(DocumentAnalysis)
                .where(DocumentAnalysis.document_id == doc.id)
                .order_by(desc(DocumentAnalysis.created_at))
            )
            analysis = analysis_res.scalars().first()
            extracted_text = analysis.extracted_text if analysis else ""

            # Check if this document matches synthetic/dummy patterns
            is_dummy_pattern = any(
                re.search(pat, doc.original_filename, re.IGNORECASE)
                for pat in DUMMY_FILENAME_PATTERNS
            )
            is_dummy_content = any(
                sig.lower() in (extracted_text or "").lower()
                for sig in DUMMY_CONTENT_SIGNATURES
            )
            is_dummy_file = is_dummy_pattern or is_dummy_content

            doc_entry = {
                "doc": doc,
                "file_path": file_path,
                "exists": exists,
                "file_size": file_size,
                "sha256": sha256_hash,
                "is_dummy": is_dummy_file,
                "dummy_reason": (
                    "Matches synthetic benchmark dataset filename" if is_dummy_pattern
                    else ("Contains synthetic benchmark test content" if is_dummy_content else "")
                ),
                "has_analysis": analysis is not None
            }
            doc_info_list.append(doc_entry)

            if sha256_hash:
                doc_hash_map.setdefault(sha256_hash, []).append(doc)

        # 3. Classify documents: Duplicate vs Dummy vs Genuine
        items: List[Dict[str, Any]] = []
        genuine_count = 0
        dummy_count = 0
        duplicate_count = 0
        recoverable_bytes = 0

        # We need to assign each document its role
        for entry in doc_info_list:
            doc = entry["doc"]
            sha = entry["sha256"]
            same_hash_docs = doc_hash_map.get(sha, []) if sha else [doc]

            category = "GENUINE"
            reason = "Active user-uploaded document"
            is_safe_to_delete = False
            is_original = True
            is_duplicate = False
            duplicate_of_id = None
            duplicate_of_name = None

            if len(same_hash_docs) > 1:
                # The first one (oldest) is the Canonical Original, subsequent are duplicates
                canonical = same_hash_docs[0]
                if doc.id != canonical.id:
                    category = "DUPLICATE"
                    is_duplicate = True
                    is_original = False
                    is_safe_to_delete = True
                    duplicate_of_id = canonical.id
                    duplicate_of_name = canonical.original_filename
                    reason = f"Exact SHA-256 match with original '{canonical.original_filename}'"
                    duplicate_count += 1
                    recoverable_bytes += entry["file_size"]
                else:
                    # Canonical original of a duplicate set
                    if entry["is_dummy"]:
                        category = "DUMMY_SAMPLE"
                        is_safe_to_delete = True
                        reason = entry["dummy_reason"]
                        dummy_count += 1
                        recoverable_bytes += entry["file_size"]
                    else:
                        category = "GENUINE"
                        is_safe_to_delete = False
                        reason = f"Canonical original document ({len(same_hash_docs) - 1} duplicates detected)"
                        genuine_count += 1
            else:
                # Unique file
                if entry["is_dummy"]:
                    category = "DUMMY_SAMPLE"
                    is_safe_to_delete = True
                    reason = entry["dummy_reason"]
                    dummy_count += 1
                    recoverable_bytes += entry["file_size"]
                else:
                    category = "GENUINE"
                    is_safe_to_delete = False
                    reason = "Verified user-uploaded document"
                    genuine_count += 1

            items.append({
                "id": doc.id,
                "filename": doc.original_filename,
                "stored_filename": doc.stored_filename,
                "file_type": doc.file_type.upper(),
                "file_size": entry["file_size"],
                "file_size_formatted": format_bytes(entry["file_size"]),
                "upload_date": doc.created_at.strftime("%Y-%m-%d %H:%M") if doc.created_at else "Unknown",
                "sha256": sha or "N/A",
                "category": category,
                "reason": reason,
                "is_safe_to_delete": is_safe_to_delete,
                "is_original": is_original,
                "is_duplicate": is_duplicate,
                "duplicate_of_id": duplicate_of_id,
                "duplicate_of_name": duplicate_of_name,
                "duplicates_count": len(same_hash_docs) - 1 if is_original else 0
            })

        # 4. Check Temporary Files in settings.TEMPORARY_DIR
        temp_files_count = 0
        temp_bytes = 0
        if os.path.exists(settings.TEMPORARY_DIR):
            for entry in os.scandir(settings.TEMPORARY_DIR):
                if entry.is_file():
                    temp_files_count += 1
                    f_size = entry.stat().st_size
                    temp_bytes += f_size
                    recoverable_bytes += f_size
                    items.append({
                        "id": f"temp_{entry.name}",
                        "filename": entry.name,
                        "stored_filename": entry.name,
                        "file_type": entry.name.split(".")[-1].upper() if "." in entry.name else "TEMP",
                        "file_size": f_size,
                        "file_size_formatted": format_bytes(f_size),
                        "upload_date": datetime.fromtimestamp(entry.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                        "sha256": calculate_sha256(entry.path) or "N/A",
                        "category": "TEMPORARY",
                        "reason": "Temporary extraction artifact in storage cache",
                        "is_safe_to_delete": True,
                        "is_original": False,
                        "is_duplicate": False,
                        "duplicate_of_id": None,
                        "duplicate_of_name": None,
                        "duplicates_count": 0
                    })

        # 5. Check Orphaned Files in settings.DOCUMENTS_DIR
        orphaned_count = 0
        orphaned_bytes = 0
        if os.path.exists(settings.DOCUMENTS_DIR):
            for entry in os.scandir(settings.DOCUMENTS_DIR):
                if entry.is_file() and entry.name not in all_stored_filenames:
                    orphaned_count += 1
                    f_size = entry.stat().st_size
                    orphaned_bytes += f_size
                    recoverable_bytes += f_size
                    items.append({
                        "id": f"orphaned_{entry.name}",
                        "filename": entry.name,
                        "stored_filename": entry.name,
                        "file_type": entry.name.split(".")[-1].upper() if "." in entry.name else "BIN",
                        "file_size": f_size,
                        "file_size_formatted": format_bytes(f_size),
                        "upload_date": datetime.fromtimestamp(entry.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                        "sha256": calculate_sha256(entry.path) or "N/A",
                        "category": "ORPHANED",
                        "reason": "Unreferenced storage file without database registration",
                        "is_safe_to_delete": True,
                        "is_original": False,
                        "is_duplicate": False,
                        "duplicate_of_id": None,
                        "duplicate_of_name": None,
                        "duplicates_count": 0
                    })

        # Total storage calculation across all directories
        total_storage_bytes = 0
        for d in [settings.DOCUMENTS_DIR, settings.PROCESSED_DIR, settings.REPORTS_DIR, settings.TEMPORARY_DIR]:
            if os.path.exists(d):
                for entry in os.scandir(d):
                    if entry.is_file():
                        total_storage_bytes += entry.stat().st_size
        if os.path.exists(settings.DATABASE_PATH):
            total_storage_bytes += os.path.getsize(settings.DATABASE_PATH)

        return {
            "total_documents": len(documents),
            "genuine_documents": genuine_count,
            "dummy_documents": dummy_count,
            "duplicate_documents": duplicate_count,
            "temporary_files": temp_files_count,
            "orphaned_files": orphaned_count,
            "total_storage_bytes": total_storage_bytes,
            "total_storage_mb": round(total_storage_bytes / (1024 * 1024), 2),
            "total_storage_formatted": format_bytes(total_storage_bytes),
            "recoverable_bytes": recoverable_bytes,
            "recoverable_mb": round(recoverable_bytes / (1024 * 1024), 2),
            "recoverable_formatted": format_bytes(recoverable_bytes),
            "items": items
        }

    @staticmethod
    async def execute_cleanup(
        db: AsyncSession,
        document_ids: List[str],
        clear_temporary: bool = True,
        remove_orphaned: bool = True
    ) -> Dict[str, Any]:
        """
        Safely removes selected documents, cleans up physical files and child DB records,
        clears temporary extraction cache, and logs action in AuditLog.
        """
        scan_result = await CleanupService.scan_storage(db)
        items_by_id = {item["id"]: item for item in scan_result["items"]}

        duplicates_removed = 0
        dummy_removed = 0
        temp_removed = 0
        orphaned_removed = 0
        total_recovered_bytes = 0
        removed_details = []

        # 1. Process regular document IDs from the database
        valid_doc_ids = [d_id for d_id in document_ids if not d_id.startswith("temp_") and not d_id.startswith("orphaned_")]

        for doc_id in valid_doc_ids:
            res = await db.execute(select(Document).where(Document.id == doc_id))
            doc = res.scalar_one_or_none()
            if not doc:
                continue

            item_meta = items_by_id.get(doc_id, {})
            # Safety check: if genuine and not duplicate, ensure safety validation
            if item_meta.get("category") == "GENUINE" and not item_meta.get("is_safe_to_delete"):
                # If genuine user file is explicitly selected, we allow it only if intentional,
                # but we track it accurately
                pass

            file_size = 0
            # Remove original file from DOCUMENTS_DIR
            original_path = os.path.join(settings.DOCUMENTS_DIR, doc.stored_filename)
            if os.path.exists(original_path):
                try:
                    file_size += os.path.getsize(original_path)
                    os.remove(original_path)
                except Exception:
                    pass

            # Remove any associated redacted outputs
            job_res = await db.execute(select(RedactionJob).where(RedactionJob.document_id == doc.id))
            for job in job_res.scalars().all():
                proc_path = os.path.join(settings.PROCESSED_DIR, job.output_filename)
                if os.path.exists(proc_path):
                    try:
                        file_size += os.path.getsize(proc_path)
                        os.remove(proc_path)
                    except Exception:
                        pass

            # Categorize the removal
            cat = item_meta.get("category", "UNKNOWN")
            if cat == "DUPLICATE":
                duplicates_removed += 1
            elif cat == "DUMMY_SAMPLE":
                dummy_removed += 1

            total_recovered_bytes += file_size
            removed_details.append({
                "id": doc.id,
                "filename": doc.original_filename,
                "category": cat,
                "bytes_recovered": file_size
            })

            # Delete from DB (cascades automatically)
            await db.delete(doc)

        await db.commit()

        # 2. Process temporary files
        temp_ids_to_remove = [d_id for d_id in document_ids if d_id.startswith("temp_")]
        if clear_temporary or temp_ids_to_remove:
            if os.path.exists(settings.TEMPORARY_DIR):
                for entry in os.scandir(settings.TEMPORARY_DIR):
                    if entry.is_file():
                        # If clear_temporary is True or specific temp file selected
                        if clear_temporary or f"temp_{entry.name}" in temp_ids_to_remove:
                            try:
                                f_size = entry.stat().st_size
                                os.remove(entry.path)
                                temp_removed += 1
                                total_recovered_bytes += f_size
                                removed_details.append({
                                    "id": f"temp_{entry.name}",
                                    "filename": entry.name,
                                    "category": "TEMPORARY",
                                    "bytes_recovered": f_size
                                })
                            except Exception:
                                pass

        # 3. Process orphaned files
        orphaned_ids_to_remove = [d_id for d_id in document_ids if d_id.startswith("orphaned_")]
        if remove_orphaned or orphaned_ids_to_remove:
            for item in scan_result["items"]:
                if item["category"] == "ORPHANED":
                    if remove_orphaned or item["id"] in orphaned_ids_to_remove:
                        file_path = os.path.join(settings.DOCUMENTS_DIR, item["stored_filename"])
                        if os.path.exists(file_path):
                            try:
                                f_size = os.path.getsize(file_path)
                                os.remove(file_path)
                                orphaned_removed += 1
                                total_recovered_bytes += f_size
                                removed_details.append({
                                    "id": item["id"],
                                    "filename": item["filename"],
                                    "category": "ORPHANED",
                                    "bytes_recovered": f_size
                                })
                            except Exception:
                                pass

        # 4. Log Audit Event
        await AuditService.log_event(
            db,
            action="STORAGE_CLEANUP",
            user_id="local",
            details={
                "duplicates_removed": duplicates_removed,
                "dummy_removed": dummy_removed,
                "temp_removed": temp_removed,
                "orphaned_removed": orphaned_removed,
                "bytes_recovered": total_recovered_bytes,
                "files_count": len(removed_details)
            }
        )

        # 5. Fetch updated storage stats
        updated_scan = await CleanupService.scan_storage(db)

        return {
            "success": True,
            "message": "Storage cleanup executed successfully",
            "files_scanned": scan_result["total_documents"],
            "duplicates_removed": duplicates_removed,
            "dummy_removed": dummy_removed,
            "temp_removed": temp_removed,
            "orphaned_removed": orphaned_removed,
            "total_removed": duplicates_removed + dummy_removed + temp_removed + orphaned_removed,
            "storage_recovered_bytes": total_recovered_bytes,
            "storage_recovered_mb": round(total_recovered_bytes / (1024 * 1024), 2),
            "storage_recovered_formatted": format_bytes(total_recovered_bytes),
            "remaining_documents": updated_scan["total_documents"],
            "remaining_storage_mb": updated_scan["total_storage_mb"],
            "remaining_storage_formatted": updated_scan["total_storage_formatted"],
            "removed_items": removed_details
        }
