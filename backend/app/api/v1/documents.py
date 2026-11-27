import os
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.core.database import get_db
from app.models.document import Document, DocumentAnalysis, RedactionJob
from app.schemas.document import DocumentResponse, DocumentListResponse
from app.services.file_storage import FileStorageService
from app.services.audit_service import AuditService

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    stored_filename, file_path, file_size = await FileStorageService.save_upload(file)
    _, ext = os.path.splitext(file.filename or "")
    file_type = ext.lower().replace(".", "")

    doc = Document(
        user_id="local",
        original_filename=file.filename or "uploaded_file",
        stored_filename=stored_filename,
        file_type=file_type,
        file_size=file_size,
        status="uploaded"
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    await AuditService.log_event(
        db,
        action="DOCUMENT_UPLOAD",
        user_id="local",
        document_id=doc.id,
        details={"filename": doc.original_filename, "size": file_size, "type": file_type}
    )

    return doc

@router.get("", response_model=DocumentListResponse)
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = None,
    status_filter: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Document)
    if search:
        query = query.where(Document.original_filename.ilike(f"%{search}%"))
    if status_filter and status_filter != "ALL":
        query = query.where(Document.status == status_filter.lower())
    query = query.order_by(desc(Document.created_at))

    # Total count
    count_query = select(func.count()).select_from(query.subquery())
    total_res = await db.execute(count_query)
    total = total_res.scalar() or 0

    # Paginated docs
    res = await db.execute(query.offset(skip).limit(limit))
    docs = res.scalars().all()

    # Enrich with analysis scores if available
    response_items = []
    for d in docs:
        analysis_res = await db.execute(
            select(DocumentAnalysis).where(DocumentAnalysis.document_id == d.id).order_by(desc(DocumentAnalysis.created_at))
        )
        latest_analysis = analysis_res.scalars().first()
        item = DocumentResponse(
            id=d.id,
            user_id=d.user_id or "local",
            original_filename=d.original_filename,
            file_type=d.file_type,
            file_size=d.file_size,
            status=d.status,
            created_at=d.created_at,
            updated_at=d.updated_at,
            risk_score=latest_analysis.risk_score if latest_analysis else None,
            risk_level=latest_analysis.risk_level if latest_analysis else None,
            total_entities=latest_analysis.total_entities if latest_analysis else None
        )
        response_items.append(item)

    return {"total": total, "documents": response_items}

@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(select(Document).where(Document.id == document_id))
    doc = res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    analysis_res = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == doc.id).order_by(desc(DocumentAnalysis.created_at))
    )
    latest_analysis = analysis_res.scalars().first()

    return DocumentResponse(
        id=doc.id,
        user_id=doc.user_id or "local",
        original_filename=doc.original_filename,
        file_type=doc.file_type,
        file_size=doc.file_size,
        status=doc.status,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
        risk_score=latest_analysis.risk_score if latest_analysis else None,
        risk_level=latest_analysis.risk_level if latest_analysis else None,
        total_entities=latest_analysis.total_entities if latest_analysis else None
    )

@router.get("/{document_id}/download-original")
@router.get("/{document_id}/original")
async def download_original_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(select(Document).where(Document.id == document_id))
    doc = res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = FileStorageService.get_upload_path(doc.stored_filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Original document file not found on disk")

    return FileResponse(
        path=file_path,
        filename=doc.original_filename,
        media_type="application/octet-stream"
    )

@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(select(Document).where(Document.id == document_id))
    doc = res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Clean up uploaded physical file
    upload_path = FileStorageService.get_upload_path(doc.stored_filename)
    if os.path.exists(upload_path):
        try:
            os.remove(upload_path)
        except Exception:
            pass

    # Clean up any redacted output files
    jobs_res = await db.execute(select(RedactionJob).where(RedactionJob.document_id == doc.id))
    for job in jobs_res.scalars().all():
        proc_path = FileStorageService.get_processed_path(job.output_filename)
        if os.path.exists(proc_path):
            try:
                os.remove(proc_path)
            except Exception:
                pass

    # Delete from database (cascades to analyses and redaction jobs)
    await db.delete(doc)
    await db.commit()

    await AuditService.log_event(
        db,
        action="DOCUMENT_DELETED",
        user_id="local",
        document_id=document_id,
        details={"original_filename": doc.original_filename}
    )

    return {"message": "Document and associated files successfully deleted"}
