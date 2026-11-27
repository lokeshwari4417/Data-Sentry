from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any, List
from datetime import datetime

class VerificationCheckResult(BaseModel):
    check_name: str
    passed: bool
    description: str
    details: Optional[Dict[str, Any]] = None

class VerificationResponse(BaseModel):
    id: str
    redaction_job_id: str
    document_id: str
    passed: bool
    remaining_leaks_count: int
    checks_performed: List[Dict[str, Any]]
    details: Dict[str, Any]
    verified_at: datetime

    model_config = ConfigDict(from_attributes=True)

VerificationResultResponse = VerificationResponse
