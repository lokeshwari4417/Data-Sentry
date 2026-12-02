from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class StorageItem(BaseModel):
    id: str
    filename: str
    stored_filename: str
    file_type: str
    file_size: int
    file_size_formatted: str
    upload_date: str
    sha256: str
    category: str  # GENUINE, DUPLICATE, DUMMY_SAMPLE, TEMPORARY, ORPHANED
    reason: str
    is_safe_to_delete: bool
    is_original: bool
    is_duplicate: bool
    duplicate_of_id: Optional[str] = None
    duplicate_of_name: Optional[str] = None
    duplicates_count: int = 0

class StorageScanResponse(BaseModel):
    total_documents: int
    genuine_documents: int
    dummy_documents: int
    duplicate_documents: int
    temporary_files: int
    orphaned_files: int
    total_storage_bytes: int
    total_storage_mb: float
    total_storage_formatted: str
    recoverable_bytes: int
    recoverable_mb: float
    recoverable_formatted: str
    items: List[StorageItem]

class CleanupRequest(BaseModel):
    document_ids: List[str]
    clear_temporary: bool = True
    remove_orphaned: bool = True

class RemovedItemDetail(BaseModel):
    id: str
    filename: str
    category: str
    bytes_recovered: int

class CleanupResponse(BaseModel):
    success: bool
    message: str
    files_scanned: int
    duplicates_removed: int
    dummy_removed: int
    temp_removed: int
    orphaned_removed: int
    total_removed: int
    storage_recovered_bytes: int
    storage_recovered_mb: float
    storage_recovered_formatted: str
    remaining_documents: int
    remaining_storage_mb: float
    remaining_storage_formatted: str
    removed_items: List[RemovedItemDetail]
