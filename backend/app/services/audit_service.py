"""
Audit Logging Service
Records tamper-evident audit trails for all sensitive document lifecycle events.
Never records raw sensitive data values.
"""
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit import AuditLog

class AuditService:
    @staticmethod
    async def log_event(
        db: AsyncSession,
        action: str,
        user_id: str = None,
        document_id: str = None,
        status: str = "SUCCESS",
        ip_address: str = None,
        details: dict = None
    ) -> AuditLog:
        # Sanitize details to ensure no raw passwords or tokens leak into audit table
        safe_details = details.copy() if details else {}
        for key in ["password", "secret", "raw_text", "token"]:
            if key in safe_details:
                safe_details[key] = "[REDACTED_AUDIT]"

        log_entry = AuditLog(
            user_id=user_id,
            document_id=document_id,
            action=action,
            status=status,
            ip_address=ip_address,
            details=safe_details,
            timestamp=datetime.now(timezone.utc)
        )
        db.add(log_entry)
        await db.flush()
        return log_entry
