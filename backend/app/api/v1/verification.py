from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.document import Document, RedactionJob, VerificationResult
from app.schemas.verification import VerificationResponse

router = APIRouter(prefix="/documents", tags=["Verification"])

@router.get("/{document_id}/verification", response_model=VerificationResponse)
async def get_verification_result(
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
        raise HTTPException(status_code=404, detail="No redaction job found for this document")

    verif_res = await db.execute(
        select(VerificationResult).where(VerificationResult.redaction_job_id == job.id)
    )
    verification = verif_res.scalar_one_or_none()
    if not verification:
        raise HTTPException(status_code=404, detail="Verification report not yet generated for this job")

    return VerificationResponse(
        id=verification.id,
        redaction_job_id=verification.redaction_job_id,
        document_id=doc.id,
        passed=verification.passed,
        remaining_leaks_count=verification.remaining_leaks_count,
        checks_performed=verification.checks_performed or [],
        details=verification.details or {},
        verified_at=verification.verified_at
    )
