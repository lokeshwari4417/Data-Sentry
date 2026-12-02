"""
Storage Manager API Router
Exposes endpoints for storage auditing, duplicate scanning, dummy/sample detection,
and safe transactional storage cleanup.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.cleanup_service import CleanupService
from app.schemas.storage import StorageScanResponse, CleanupRequest, CleanupResponse

router = APIRouter(prefix="/storage", tags=["Storage Manager"])

@router.get("/scan", response_model=StorageScanResponse)
async def scan_storage(
    db: AsyncSession = Depends(get_db)
):
    """
    Performs a full vault storage audit:
    - Calculates SHA-256 for all documents
    - Discovers exact duplicates
    - Flags synthetic benchmark sample documents
    - Detects temporary and orphaned files
    - Calculates recoverable storage space
    """
    result = await CleanupService.scan_storage(db)
    return result

@router.post("/cleanup", response_model=CleanupResponse)
async def execute_cleanup(
    request: CleanupRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Executes safe cleanup on selected documents:
    - Permanently deletes physical files from disk
    - Transactionally deletes database records (cascading child relations)
    - Optionally clears temporary cache and orphaned files
    - Returns detailed reclamation metrics
    """
    if not request.document_ids and not request.clear_temporary and not request.remove_orphaned:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No files or cleanup actions specified"
        )

    result = await CleanupService.execute_cleanup(
        db=db,
        document_ids=request.document_ids,
        clear_temporary=request.clear_temporary,
        remove_orphaned=request.remove_orphaned
    )
    return result
