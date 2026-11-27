from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime

class DocumentBase(BaseModel):
    original_filename: str
    file_type: str
    file_size: int

class DocumentResponse(DocumentBase):
    id: str
    user_id: Optional[str] = "local"
    status: str
    created_at: datetime
    updated_at: datetime
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    total_entities: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)

class DocumentListResponse(BaseModel):
    total: int
    documents: List[DocumentResponse]
