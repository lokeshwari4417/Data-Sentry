from fastapi import APIRouter
from app.api.v1 import (
    documents,
    analysis,
    redaction,
    verification,
    reports,
    dashboard,
    audit,
    settings,
    storage_manager,
)

api_router = APIRouter()
api_router.include_router(documents.router)
api_router.include_router(analysis.router)
api_router.include_router(redaction.router)
api_router.include_router(verification.router)
api_router.include_router(reports.router)
api_router.include_router(dashboard.router)
api_router.include_router(audit.router)
api_router.include_router(settings.router)
api_router.include_router(storage_manager.router)
