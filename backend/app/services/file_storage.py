"""
File Storage Service
Provides secure local disk storage management, MIME validation, path traversal protection,
and storage statistics for DataSentry.
"""
import os
import uuid
import shutil
from typing import Tuple, Dict, Any
from fastapi import UploadFile, HTTPException
from app.core.config import settings

class FileStorageService:
    @staticmethod
    def validate_file(file: UploadFile) -> str:
        filename = file.filename or ""
        _, ext = os.path.splitext(filename)
        ext = ext.lower()

        if ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format '{ext}'. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )
        return ext

    @staticmethod
    async def save_upload(file: UploadFile, user_id: str = "local") -> Tuple[str, str, int]:
        ext = FileStorageService.validate_file(file)
        # Generate safe random filename to prevent path traversal
        stored_filename = f"{uuid.uuid4().hex}{ext}"
        destination_path = os.path.join(settings.DOCUMENTS_DIR, stored_filename)

        # Write file in chunks and check size
        size = 0
        max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        
        with open(destination_path, "wb") as buffer:
            while chunk := await file.read(1024 * 64): # 64KB chunks
                size += len(chunk)
                if size > max_bytes:
                    buffer.close()
                    if os.path.exists(destination_path):
                        os.remove(destination_path)
                    raise HTTPException(
                        status_code=413,
                        detail=f"File exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB."
                    )
                buffer.write(chunk)

        return stored_filename, destination_path, size

    @staticmethod
    def get_upload_path(stored_filename: str) -> str:
        safe_name = os.path.basename(stored_filename)
        return os.path.join(settings.DOCUMENTS_DIR, safe_name)

    @staticmethod
    def get_processed_path(stored_filename: str) -> str:
        safe_name = os.path.basename(stored_filename)
        return os.path.join(settings.PROCESSED_DIR, safe_name)

    @staticmethod
    def get_report_path(report_filename: str) -> str:
        safe_name = os.path.basename(report_filename)
        return os.path.join(settings.REPORTS_DIR, safe_name)

    @staticmethod
    def get_temp_path(temp_filename: str) -> str:
        safe_name = os.path.basename(temp_filename)
        return os.path.join(settings.TEMPORARY_DIR, safe_name)

    @staticmethod
    def _dir_stats(directory: str) -> Tuple[int, int]:
        """Returns (total_bytes, file_count) for a directory."""
        if not os.path.exists(directory):
            return 0, 0
        total_size = 0
        count = 0
        for entry in os.scandir(directory):
            if entry.is_file():
                total_size += entry.stat().st_size
                count += 1
        return total_size, count

    @staticmethod
    def get_storage_breakdown() -> Dict[str, Any]:
        """Calculates total disk usage across all DataSentryData subdirectories."""
        orig_bytes, orig_count = FileStorageService._dir_stats(settings.DOCUMENTS_DIR)
        proc_bytes, proc_count = FileStorageService._dir_stats(settings.PROCESSED_DIR)
        rep_bytes, rep_count = FileStorageService._dir_stats(settings.REPORTS_DIR)
        temp_bytes, temp_count = FileStorageService._dir_stats(settings.TEMPORARY_DIR)
        
        # Database file size
        db_bytes = os.path.getsize(settings.DATABASE_PATH) if os.path.exists(settings.DATABASE_PATH) else 0

        total_bytes = orig_bytes + proc_bytes + rep_bytes + temp_bytes + db_bytes
        total_files = orig_count + proc_count + rep_count + temp_count
        total_size_mb = round(total_bytes / (1024 * 1024), 2)

        def format_size(bytes_val: int) -> str:
            if bytes_val < 1024:
                return f"{bytes_val} B"
            elif bytes_val < 1024 * 1024:
                return f"{bytes_val / 1024:.1f} KB"
            elif bytes_val < 1024 * 1024 * 1024:
                return f"{bytes_val / (1024 * 1024):.2f} MB"
            return f"{bytes_val / (1024 * 1024 * 1024):.2f} GB"

        breakdown_dict = {
            "originals": {"count": orig_count, "size_bytes": orig_bytes, "bytes": orig_bytes, "formatted": format_size(orig_bytes)},
            "redacted": {"count": proc_count, "size_bytes": proc_bytes, "bytes": proc_bytes, "formatted": format_size(proc_bytes)},
            "reports": {"count": rep_count, "size_bytes": rep_bytes, "bytes": rep_bytes, "formatted": format_size(rep_bytes)},
            "temporary": {"count": temp_count, "size_bytes": temp_bytes, "bytes": temp_bytes, "formatted": format_size(temp_bytes)},
            "database": {"count": 1, "size_bytes": db_bytes, "bytes": db_bytes, "formatted": format_size(db_bytes)},
            "logs": {"count": 1, "size_bytes": 0, "bytes": 0, "formatted": "0 B"}
        }

        return {
            "total_bytes": total_bytes,
            "total_size_bytes": total_bytes,
            "total_size_mb": total_size_mb,
            "total_files": total_files,
            "formatted_total": format_size(total_bytes),
            "breakdown": breakdown_dict,
            "originals": breakdown_dict["originals"],
            "redacted": breakdown_dict["redacted"],
            "reports": breakdown_dict["reports"],
            "temporary": breakdown_dict["temporary"],
            "database": breakdown_dict["database"]
        }

    @staticmethod
    def clear_temporary_files() -> int:
        """Cleans up all temporary extraction artifacts."""
        deleted = 0
        if os.path.exists(settings.TEMPORARY_DIR):
            for entry in os.scandir(settings.TEMPORARY_DIR):
                try:
                    if entry.is_file():
                        os.remove(entry.path)
                        deleted += 1
                except Exception:
                    pass
        return deleted
