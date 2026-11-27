import os
import uuid
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.document import Document, DocumentAnalysis, RedactionJob, VerificationResult
from app.services.file_storage import FileStorageService
from app.services.report_generator import PrivacyReportGenerator

router = APIRouter(prefix="/documents", tags=["Reports"])

@router.get("/{document_id}/report")
async def download_privacy_report(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    doc_res = await db.execute(select(Document).where(Document.id == document_id))
    doc = doc_res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    analysis_res = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id).order_by(desc(DocumentAnalysis.created_at))
    )
    analysis = analysis_res.scalars().first()
    if not analysis:
        raise HTTPException(status_code=400, detail="Document has not been analyzed yet")

    job_res = await db.execute(
        select(RedactionJob).where(RedactionJob.document_id == document_id).order_by(desc(RedactionJob.created_at))
    )
    job = job_res.scalars().first()

    verif = None
    if job:
        verif_res = await db.execute(
            select(VerificationResult).where(VerificationResult.redaction_job_id == job.id)
        )
        verif = verif_res.scalar_one_or_none()

    report_filename = f"report_{uuid.uuid4().hex}.pdf"
    report_path = FileStorageService.get_report_path(report_filename)

    PrivacyReportGenerator.generate_pdf_report(
        output_path=report_path,
        document_name=doc.original_filename,
        risk_score=analysis.risk_score,
        risk_level=analysis.risk_level,
        total_entities=analysis.total_entities,
        category_breakdown=analysis.category_breakdown or {},
        verification_passed=verif.passed if verif else False,
        redacted_count=job.entity_count if job else 0
    )

    return FileResponse(
        path=report_path,
        filename=f"DataSentry_PrivacyReport_{doc.original_filename}.pdf",
        media_type="application/pdf"
    )
