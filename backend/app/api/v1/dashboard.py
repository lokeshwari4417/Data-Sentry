from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.core.database import get_db
from app.models.document import Document, DocumentAnalysis, RedactionJob
from app.models.audit import AuditLog
from app.schemas.dashboard import DashboardOverview
from app.services.file_storage import FileStorageService
from typing import List, Dict, Any

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/overview")
async def get_dashboard_overview(
    db: AsyncSession = Depends(get_db)
):
    # 1. Total documents
    doc_count_res = await db.execute(select(func.count(Document.id)))
    total_docs = doc_count_res.scalar() or 0

    # 2. Total entities detected & Risk calculations (deduplicated by latest analysis per document)
    analyses_res = await db.execute(
        select(DocumentAnalysis)
        .order_by(desc(DocumentAnalysis.created_at))
    )
    all_analyses = analyses_res.scalars().all()
    latest_by_doc = {}
    for a in all_analyses:
        if a.document_id not in latest_by_doc:
            latest_by_doc[a.document_id] = a
    analyses = list(latest_by_doc.values())

    total_entities = sum(a.total_entities for a in analyses)
    high_risk_docs = sum(1 for a in analyses if a.risk_score >= 60.0)
    avg_score = round(sum(a.risk_score for a in analyses) / len(analyses), 1) if analyses else 0.0

    # 3. Documents protected (redacted)
    protected_res = await db.execute(
        select(func.count(Document.id)).where(Document.status == "redacted")
    )
    protected_docs = protected_res.scalar() or 0

    # 4. Recent activity from AuditLog
    activity_res = await db.execute(
        select(AuditLog).order_by(desc(AuditLog.timestamp)).limit(8)
    )
    recent_logs = activity_res.scalars().all()
    recent_activity = [
        {
            "id": log.id,
            "action": log.action,
            "status": log.status,
            "timestamp": log.timestamp.isoformat(),
            "document_id": log.document_id,
            "details": log.details or {}
        }
        for log in recent_logs
    ]

    # 5. Risk distribution
    risk_distribution = {
        "LOW": sum(1 for a in analyses if a.risk_level == "LOW"),
        "MEDIUM": sum(1 for a in analyses if a.risk_level == "MEDIUM"),
        "HIGH": sum(1 for a in analyses if a.risk_level == "HIGH"),
        "CRITICAL": sum(1 for a in analyses if a.risk_level == "CRITICAL"),
    }

    # 6. Category distribution
    cat_dist = {}
    for a in analyses:
        for cat, cnt in (a.category_breakdown or {}).items():
            cat_dist[cat] = cat_dist.get(cat, 0) + cnt

    # 7. Storage Breakdown
    storage_breakdown = FileStorageService.get_storage_breakdown()

    return {
        "total_documents": total_docs,
        "total_entities_detected": total_entities,
        "documents_protected": protected_docs,
        "high_risk_documents": high_risk_docs,
        "average_risk_score": avg_score,
        "recent_activity": recent_activity,
        "risk_distribution": risk_distribution,
        "category_distribution": cat_dist,
        "storage": storage_breakdown
    }

@router.get("/activity")
async def get_dashboard_activity(
    skip: int = Query(0, ge=0),
    limit: int = Query(30, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(
        select(AuditLog)
        .order_by(desc(AuditLog.timestamp))
        .offset(skip)
        .limit(limit)
    )
    logs = res.scalars().all()
    return logs
