from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime

class RedactionSelectionItem(BaseModel):
    entity_id: Optional[str] = None
    custom_box: Optional[Dict[str, float]] = None # {page, x0, y0, x1, y1}
    action: str = "REDACT" # REDACT or IGNORE

class RedactionRequest(BaseModel):
    redaction_style: str = "SOLID_BLACK" # SOLID_BLACK, CUSTOM_COLOR, TEXT_REDACTED, CATEGORY_LABEL
    custom_color: Optional[str] = "#000000"
    selections: List[RedactionSelectionItem]
    replacement_text: Optional[str] = "[REDACTED]"

class RedactionResponse(BaseModel):
    id: str
    document_id: str
    output_filename: str
    redaction_style: str
    status: str
    entity_count: int
    download_url: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
