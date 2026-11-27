import os
import shutil
import zipfile
import tempfile
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.core.database import get_db
from app.core.config import settings as app_settings
from app.models.document import Document, DocumentAnalysis, DetectedEntity, RedactionJob, RedactionSelection, VerificationResult
from app.models.settings import ApplicationSettings
from app.models.audit import AuditLog
from app.schemas.dashboard import UserSettingsResponse, UserSettingsUpdate
from app.services.file_storage import FileStorageService
from app.services.audit_service import AuditService

router = APIRouter(prefix="/settings", tags=["Settings"])

@router.get("", response_model=UserSettingsResponse)
async def get_application_settings(
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(select(ApplicationSettings))
    app_set = res.scalars().first()
    if not app_set:
        app_set = ApplicationSettings(id="default", theme="light")
        db.add(app_set)
        await db.commit()
        await db.refresh(app_set)
    return app_set

@router.put("", response_model=UserSettingsResponse)
async def update_application_settings(
    settings_in: UserSettingsUpdate,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(select(ApplicationSettings))
    app_set = res.scalars().first()
    if not app_set:
        app_set = ApplicationSettings(id="default", theme="light")
        db.add(app_set)

    if settings_in.theme is not None:
        app_set.theme = settings_in.theme
    if settings_in.default_redaction_style is not None:
        app_set.default_redaction_style = settings_in.default_redaction_style
    if settings_in.data_retention_days is not None:
        app_set.data_retention_days = settings_in.data_retention_days
    if settings_in.auto_verify is not None:
        app_set.auto_verify = settings_in.auto_verify
    if settings_in.mask_logs is not None:
        app_set.mask_logs = settings_in.mask_logs

    await db.commit()
    await db.refresh(app_set)
    return app_set

@router.get("/storage")
async def get_storage_stats():
    """Returns real storage breakdown across all directories."""
    return FileStorageService.get_storage_breakdown()

@router.post("/clear-temp")
async def clear_temporary_files(
    db: AsyncSession = Depends(get_db)
):
    """Deletes temporary extraction artifacts."""
    deleted_count = FileStorageService.clear_temporary_files()
    await AuditService.log_event(
        db,
        action="TEMPORARY_FILES_CLEARED",
        user_id="local",
        details={"files_removed": deleted_count}
    )
    return {
        "message": f"Successfully cleared {deleted_count} temporary files",
        "files_cleared": deleted_count,
        "deleted_files": deleted_count,
        "cleared_mb": 0.0
    }

@router.get("/backup")
async def export_data_backup(
    db: AsyncSession = Depends(get_db)
):
    """Creates a downloadable ZIP snapshot of the entire DataSentryData vault."""
    backup_temp_dir = tempfile.gettempdir()
    zip_path = os.path.join(backup_temp_dir, "DataSentry_Backup.zip")

    # Write zip file containing database and documents
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        data_dir = app_settings.DATA_DIR
        for root, _, files in os.walk(data_dir):
            for file in files:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, data_dir)
                zipf.write(file_path, rel_path)

    await AuditService.log_event(
        db,
        action="VAULT_BACKUP_EXPORTED",
        user_id="local",
        details={"backup_size_bytes": os.path.getsize(zip_path)}
    )

    return FileResponse(
        path=zip_path,
        filename="DataSentry_Vault_Backup.zip",
        media_type="application/zip"
    )

@router.post("/restore")
async def restore_data_backup(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """Restores files from an uploaded DataSentry ZIP backup."""
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Invalid backup file format. Must be a .zip file.")

    temp_zip = os.path.join(tempfile.gettempdir(), f"restore_{file.filename}")
    with open(temp_zip, "wb") as f:
        content = await file.read()
        f.write(content)

    try:
        with zipfile.ZipFile(temp_zip, 'r') as zipf:
            zipf.extractall(app_settings.DATA_DIR)
        
        await AuditService.log_event(
            db,
            action="VAULT_BACKUP_RESTORED",
            user_id="local",
            details={"filename": file.filename}
        )
        return {"message": "Backup restored successfully. Please refresh the page."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to extract backup: {str(e)}")
    finally:
        if os.path.exists(temp_zip):
            os.remove(temp_zip)

@router.post("/reset", status_code=status.HTTP_200_OK)
async def reset_all_application_data(
    db: AsyncSession = Depends(get_db)
):
    """Permanently purges all documents, analysis records, redaction jobs, and storage files."""
    # 1. Delete all database records
    await db.execute(delete(VerificationResult))
    await db.execute(delete(RedactionSelection))
    await db.execute(delete(RedactionJob))
    await db.execute(delete(DetectedEntity))
    await db.execute(delete(DocumentAnalysis))
    await db.execute(delete(Document))
    await db.execute(delete(AuditLog))
    await db.commit()

    # 2. Clear disk directories
    for directory in [
        app_settings.DOCUMENTS_DIR,
        app_settings.PROCESSED_DIR,
        app_settings.REPORTS_DIR,
        app_settings.TEMPORARY_DIR
    ]:
        if os.path.exists(directory):
            for entry in os.scandir(directory):
                try:
                    if entry.is_file():
                        os.remove(entry.path)
                    elif entry.is_dir():
                        shutil.rmtree(entry.path)
                except Exception:
                    pass

    return {"message": "All document data, analyses, and files have been permanently cleared."}
