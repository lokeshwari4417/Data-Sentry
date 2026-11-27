import os
import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.document import Document, DocumentAnalysis, DetectedEntity, RedactionJob, RedactionSelection, VerificationResult
from app.schemas.redaction import RedactionRequest, RedactionResponse
from app.services.file_storage import FileStorageService
from app.services.audit_service import AuditService
from app.redaction.engine import PermanentRedactionEngine
from app.verification.verifier import RedactionVerifier

router = APIRouter(prefix="/documents", tags=["Redaction"])

@router.post("/{document_id}/redact", response_model=RedactionResponse)
async def redact_document(
    document_id: str,
    request: RedactionRequest,
    db: AsyncSession = Depends(get_db)
):
    doc_res = await db.execute(select(Document).where(Document.id == document_id))
    doc = doc_res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    input_path = FileStorageService.get_upload_path(doc.stored_filename)
    if not os.path.exists(input_path):
        raise HTTPException(status_code=404, detail="Source document missing from storage")

    # Get latest analysis
    analysis_res = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id).order_by(desc(DocumentAnalysis.created_at))
    )
    analysis = analysis_res.scalars().first()
    if not analysis:
        raise HTTPException(status_code=400, detail="Document must be analyzed before redaction")

    # Collect selected entity ids
    selected_entity_ids = [s.entity_id for s in request.selections if s.action == "REDACT" and s.entity_id]
    
    # Query corresponding detected entity records
    ent_res = await db.execute(
        select(DetectedEntity).where(DetectedEntity.id.in_(selected_entity_ids))
    )
    selected_entities = ent_res.scalars().all()

    target_dicts = []
    for ent in selected_entities:
        target_dicts.append({
            "text": ent.text,
            "category": ent.category,
            "entity_type": ent.entity_type,
            "page_number": ent.page_number,
            "start_char": ent.start_char,
            "end_char": ent.end_char,
            "bounding_box": ent.bounding_box
        })

    # Prepare output path in PROCESSED_DIR
    _, ext = os.path.splitext(doc.stored_filename)
    output_filename = f"redacted_{uuid.uuid4().hex}{ext}"
    output_path = FileStorageService.get_processed_path(output_filename)

    # Execute Permanent Redaction Engine
    result = PermanentRedactionEngine.redact_document(
        input_path=input_path,
        output_path=output_path,
        file_type=doc.file_type,
        target_entities=target_dicts,
        redaction_style=request.redaction_style or "SOLID_BLACK",
        custom_color=request.custom_color or "#000000",
        replacement_text=request.replacement_text or "[REDACTED]"
    )

    if not (result.get("success") or result.get("status") == "COMPLETED"):
        raise HTTPException(status_code=500, detail=f"Permanent redaction failed: {result.get('error')}")

    # Create RedactionJob DB Record
    job = RedactionJob(
        document_id=doc.id,
        output_filename=output_filename,
        redaction_style=request.redaction_style or "SOLID_BLACK",
        status="completed",
        entity_count=result.get("entities_redacted") or result.get("redacted_count") or len(selected_entities)
    )
    db.add(job)
    await db.flush()

    # Save Selection Items
    for sel in request.selections:
        db.add(RedactionSelection(
            redaction_job_id=job.id,
            entity_id=sel.entity_id,
            action=sel.action
        ))

    # Automatic Post-Redaction Multi-Layer Forensic Verification
    verif_res = RedactionVerifier.verify(
        file_path=output_path,
        file_type=doc.file_type,
        redacted_entities=target_dicts
    )

    verification_record = VerificationResult(
        redaction_job_id=job.id,
        passed=verif_res["passed"],
        remaining_leaks_count=verif_res["remaining_leaks_count"],
        checks_performed=verif_res["checks_performed"],
        details=verif_res["details"]
    )
    db.add(verification_record)

    # Update document status to redacted
    doc.status = "redacted"
    await db.commit()
    await db.refresh(job)

    # Audit Logging
    await AuditService.log_event(
        db,
        action="PERMANENT_REDACTION_APPLIED",
        user_id="local",
        document_id=doc.id,
        details={
            "style": job.redaction_style,
            "redacted_entities_count": job.entity_count,
            "verification_passed": verif_res["passed"]
        }
    )

    return RedactionResponse(
        id=job.id,
        document_id=job.document_id,
        output_filename=job.output_filename,
        redaction_style=job.redaction_style,
        status=job.status,
        entity_count=job.entity_count,
        download_url=f"/api/documents/{doc.id}/download",
        created_at=job.created_at
    )

@router.get("/{document_id}/download")
async def download_redacted_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    doc_res = await db.execute(select(Document).where(Document.id == document_id))
    doc = doc_res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    job_res = await db.execute(
        select(RedactionJob)
        .where(RedactionJob.document_id == document_id)
        .order_by(desc(RedactionJob.created_at))
    )
    job = job_res.scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="No redacted output available for this document")

    file_path = FileStorageService.get_processed_path(job.output_filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Redacted file missing from disk storage")

    # Audit download event
    await AuditService.log_event(
        db,
        action="DOCUMENT_DOWNLOAD",
        user_id="local",
        document_id=doc.id,
        details={"type": "redacted_protected_copy"}
    )

    # Map proper content types
    media_types = {
        "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg"
    }
    media_type = media_types.get(doc.file_type.lower(), "application/octet-stream")

    return FileResponse(
        path=file_path,
        filename=f"protected_{doc.original_filename}",
        media_type=media_type
    )
