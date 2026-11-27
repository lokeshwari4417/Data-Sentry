import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Integer, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class ApplicationSettings(Base):
    __tablename__ = "application_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default="default")
    theme: Mapped[str] = mapped_column(String(20), default="light") # light
    default_redaction_style: Mapped[str] = mapped_column(String(50), default="SOLID_BLACK")
    data_retention_days: Mapped[int] = mapped_column(Integer, default=30)
    auto_verify: Mapped[bool] = mapped_column(Boolean, default=True)
    mask_logs: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

# Alias for backwards compatibility if needed
UserSettings = ApplicationSettings
