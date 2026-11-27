from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class DashboardOverview(BaseModel):
    total_documents: int
    total_entities_detected: int
    documents_protected: int
    high_risk_documents: int
    average_risk_score: float
    recent_activity: List[Dict[str, Any]]
    risk_distribution: Dict[str, int]
    category_distribution: Dict[str, int]

class UserSettingsResponse(BaseModel):
    theme: str
    default_redaction_style: str
    data_retention_days: int
    auto_verify: bool
    mask_logs: bool

class UserSettingsUpdate(BaseModel):
    theme: Optional[str] = None
    default_redaction_style: Optional[str] = None
    data_retention_days: Optional[int] = None
    auto_verify: Optional[bool] = None
    mask_logs: Optional[bool] = None
