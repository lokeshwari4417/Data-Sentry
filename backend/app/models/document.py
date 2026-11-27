import uuid
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True, default="local", index=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(20), nullable=False) # pdf, docx, png, jpg, etc.
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="uploaded", index=True) # uploaded, analyzing, analyzed, redacting, redacted, error
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    analyses = relationship("DocumentAnalysis", back_populates="document", cascade="all, delete-orphan")
    redaction_jobs = relationship("RedactionJob", back_populates="document", cascade="all, delete-orphan")

class DocumentAnalysis(Base):
    __tablename__ = "document_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id: Mapped[str] = mapped_column(String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    risk_score: Mapped[float] = mapped_column(Float, default=0.0)
    risk_level: Mapped[str] = mapped_column(String(20), default="LOW") # LOW, MEDIUM, HIGH, CRITICAL
    total_entities: Mapped[int] = mapped_column(Integer, default=0)
    processing_time_ms: Mapped[int] = mapped_column(Integer, default=0)
    extracted_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category_breakdown: Mapped[Optional[dict]] = mapped_column(JSON, default=dict) # e.g. {"Personal": 3, "Financial": 2}
    risk_breakdown: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    page_count: Mapped[int] = mapped_column(Integer, default=1)
    page_texts: Mapped[Optional[dict]] = mapped_column(JSON, default=dict) # { "1": "page 1 text..." }
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    document = relationship("Document", back_populates="analyses")
    detected_entities = relationship("DetectedEntity", back_populates="analysis", cascade="all, delete-orphan")

class DetectedEntity(Base):
    __tablename__ = "detected_entities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id: Mapped[str] = mapped_column(String(36), ForeignKey("document_analyses.id", ondelete="CASCADE"), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. AADHAAR, PAN, CREDIT_CARD, EMAIL, PHONE, SECRET_KEY
    category: Mapped[str] = mapped_column(String(50), nullable=False) # Personal, Financial, Confidential, Other
    text: Mapped[str] = mapped_column(String(500), nullable=False) # The actual text or partially masked
    masked_value: Mapped[str] = mapped_column(String(500), nullable=False)
    start_char: Mapped[int] = mapped_column(Integer, default=0)
    end_char: Mapped[int] = mapped_column(Integer, default=0)
    page_number: Mapped[int] = mapped_column(Integer, default=1)
    bounding_box: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # {x0, y0, x1, y1}
    confidence: Mapped[float] = mapped_column(Float, default=0.85)
    severity: Mapped[str] = mapped_column(String(20), default="MEDIUM") # LOW, MEDIUM, HIGH, CRITICAL
    detection_method: Mapped[str] = mapped_column(String(50), default="PATTERN_NLP")
    explanation: Mapped[str] = mapped_column(String(500), default="Pattern detected.")
    is_custom: Mapped[bool] = mapped_column(Boolean, default=False)

    analysis = relationship("DocumentAnalysis", back_populates="detected_entities")

class RedactionJob(Base):
    __tablename__ = "redaction_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id: Mapped[str] = mapped_column(String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    output_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    redaction_style: Mapped[str] = mapped_column(String(50), default="SOLID_BLACK") # SOLID_BLACK, CUSTOM_COLOR, TEXT_REDACTED, CATEGORY_LABEL
    status: Mapped[str] = mapped_column(String(50), default="completed") # pending, processing, completed, error
    entity_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    document = relationship("Document", back_populates="redaction_jobs")
    selections = relationship("RedactionSelection", back_populates="redaction_job", cascade="all, delete-orphan")
    verification = relationship("VerificationResult", back_populates="redaction_job", uselist=False, cascade="all, delete-orphan")

class RedactionSelection(Base):
    __tablename__ = "redaction_selections"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    redaction_job_id: Mapped[str] = mapped_column(String(36), ForeignKey("redaction_jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    entity_id: Mapped[str] = mapped_column(String(36), nullable=False)
    action: Mapped[str] = mapped_column(String(20), default="REDACT") # REDACT, IGNORE

    redaction_job = relationship("RedactionJob", back_populates="selections")

class VerificationResult(Base):
    __tablename__ = "verification_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    redaction_job_id: Mapped[str] = mapped_column(String(36), ForeignKey("redaction_jobs.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    passed: Mapped[bool] = mapped_column(Boolean, default=False)
    remaining_leaks_count: Mapped[int] = mapped_column(Integer, default=0)
    checks_performed: Mapped[dict] = mapped_column(JSON, default=list) # List of checks with pass/fail
    details: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    verified_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    redaction_job = relationship("RedactionJob", back_populates="verification")
