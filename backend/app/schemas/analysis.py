from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime

class DetectedEntityResponse(BaseModel):
    id: str
    entity_type: str
    category: str
    text: Optional[str] = None
    masked_value: str
    start_char: int
    end_char: int
    page_number: int
    bounding_box: Optional[Dict[str, float]] = None # {x0, y0, x1, y1}
    confidence: float
    severity: str # LOW, MEDIUM, HIGH, CRITICAL
    detection_method: str
    explanation: str
    is_custom: bool

    model_config = ConfigDict(from_attributes=True)

class DocumentAnalysisResponse(BaseModel):
    id: str
    document_id: str
    risk_score: float
    risk_level: str
    total_entities: int
    processing_time_ms: int
    category_breakdown: Dict[str, int]
    risk_breakdown: Dict[str, Any]
    page_count: int
    page_texts: Optional[Dict[str, str]] = None
    entities: List[DetectedEntityResponse]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CustomEntityCreate(BaseModel):
    text: str
    entity_type: str = "CUSTOM_CONFIDENTIAL"
    category: str = "Confidential"
    page_number: int = 1
    severity: str = "HIGH"
