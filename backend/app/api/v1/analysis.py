import time
import os
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.document import Document, DocumentAnalysis, DetectedEntity
from app.schemas.analysis import DocumentAnalysisResponse, CustomEntityCreate
from app.services.file_storage import FileStorageService
from app.services.audit_service import AuditService
from app.document_processing.extractor import DocumentExtractor
from app.ai.detector import detector
from app.ai.risk_scorer import calculate_privacy_risk_score

router = APIRouter(prefix="/documents", tags=["Analysis"])

@router.post("/{document_id}/analyze", response_model=DocumentAnalysisResponse)
async def analyze_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(select(Document).where(Document.id == document_id))
    doc = res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = FileStorageService.get_upload_path(doc.stored_filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Underlying document file missing from storage")

    start_time = time.time()
    doc.status = "analyzing"
    await db.commit()

    try:
        # 1. Text extraction & page decomposition
        extracted = DocumentExtractor.extract(file_path, doc.file_type)
        page_texts = extracted.get("page_texts", {})
        page_words = extracted.get("page_words", {})
        page_count = extracted.get("page_count", 1)

        # 2. Run Sensitive Data Detection per page
        all_detected = []
        for page_num_str, page_content in page_texts.items():
            p_num = int(page_num_str)
            p_entities = detector.detect_entities_in_text(page_content, page_number=p_num)
            
            # Map word bounding boxes if available
            words_for_page = page_words.get(page_num_str, [])
            for ent in p_entities:
                raw_text = ent["text"].lower()
                for w in words_for_page:
                    if w.get("text", "").lower() in raw_text:
                        ent["bounding_box"] = {
                            "x0": w["x0"],
                            "y0": w["y0"],
                            "x1": w["x1"],
                            "y1": w["y1"]
                        }
                        break
            all_detected.extend(p_entities)

        # 3. Privacy Risk Scoring
        risk_score, risk_level, risk_breakdown = calculate_privacy_risk_score(all_detected)
        processing_time_ms = int((time.time() - start_time) * 1000)

        # Category Breakdown
        cat_breakdown = {}
        for ent in all_detected:
            c = ent.get("category", "Other")
            cat_breakdown[c] = cat_breakdown.get(c, 0) + 1

        # 4. Save Analysis Record
        analysis = DocumentAnalysis(
            document_id=doc.id,
            risk_score=risk_score,
            risk_level=risk_level,
            total_entities=len(all_detected),
            processing_time_ms=processing_time_ms,
            extracted_text=extracted.get("full_text", "")[:20000],
            category_breakdown=cat_breakdown,
            risk_breakdown=risk_breakdown,
            page_count=page_count,
            page_texts=page_texts
        )
        db.add(analysis)
        await db.flush()

        # Save Detected Entities
        for ent in all_detected:
            entity_rec = DetectedEntity(
                analysis_id=analysis.id,
                entity_type=ent["entity_type"],
                category=ent["category"],
                text=ent["text"],
                masked_value=ent["masked_value"],
                start_char=ent.get("start_char", 0),
                end_char=ent.get("end_char", 0),
                page_number=ent.get("page_number", 1),
                bounding_box=ent.get("bounding_box"),
                confidence=ent.get("confidence", 0.85),
                severity=ent.get("severity", "MEDIUM"),
                detection_method=ent.get("detection_method", "PATTERN_NLP"),
                explanation=ent.get("explanation", "Detected sensitive item"),
                is_custom=False
            )
            db.add(entity_rec)

        doc.status = "analyzed"
        await db.commit()
        await db.refresh(analysis)

        # Load entities for response
        entities_res = await db.execute(
            select(DetectedEntity).where(DetectedEntity.analysis_id == analysis.id)
        )
        entities_list = entities_res.scalars().all()

        await AuditService.log_event(
            db,
            action="DOCUMENT_ANALYSIS_COMPLETED",
            user_id="local",
            document_id=doc.id,
            details={
                "risk_score": risk_score,
                "risk_level": risk_level,
                "entities": len(all_detected)
            }
        )

        return DocumentAnalysisResponse(
            id=analysis.id,
            document_id=analysis.document_id,
            risk_score=analysis.risk_score,
            risk_level=analysis.risk_level,
            total_entities=analysis.total_entities,
            processing_time_ms=analysis.processing_time_ms,
            category_breakdown=analysis.category_breakdown or {},
            risk_breakdown=analysis.risk_breakdown or {},
            page_count=analysis.page_count,
            page_texts=analysis.page_texts or {},
            entities=entities_list,
            created_at=analysis.created_at
        )

    except Exception as e:
        doc.status = "error"
        await db.commit()
        raise HTTPException(status_code=500, detail=f"Document analysis failed: {str(e)}")

@router.get("/{document_id}/analysis", response_model=DocumentAnalysisResponse)
async def get_document_analysis(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(
        select(DocumentAnalysis)
        .where(DocumentAnalysis.document_id == document_id)
        .order_by(desc(DocumentAnalysis.created_at))
    )
    analysis = res.scalars().first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found for this document")

    entities_res = await db.execute(
        select(DetectedEntity).where(DetectedEntity.analysis_id == analysis.id)
    )
    entities = entities_res.scalars().all()

    return DocumentAnalysisResponse(
        id=analysis.id,
        document_id=analysis.document_id,
        risk_score=analysis.risk_score,
        risk_level=analysis.risk_level,
        total_entities=analysis.total_entities,
        processing_time_ms=analysis.processing_time_ms,
        category_breakdown=analysis.category_breakdown or {},
        risk_breakdown=analysis.risk_breakdown or {},
        page_count=analysis.page_count,
        page_texts=analysis.page_texts or {},
        entities=entities,
        created_at=analysis.created_at
    )

@router.post("/{document_id}/custom-entity", status_code=status.HTTP_201_CREATED)
async def add_custom_entity(
    document_id: str,
    custom_in: CustomEntityCreate,
    db: AsyncSession = Depends(get_db)
):
    doc_res = await db.execute(select(Document).where(Document.id == document_id))
    doc = doc_res.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    analysis_res = await db.execute(
        select(DocumentAnalysis)
        .where(DocumentAnalysis.document_id == document_id)
        .order_by(desc(DocumentAnalysis.created_at))
    )
    analysis = analysis_res.scalars().first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis record not found. Run analysis first.")

    target_text = custom_in.text.strip()
    masked = target_text[:2] + "*" * max(4, len(target_text) - 4) + target_text[-2:] if len(target_text) > 4 else "****"

    entity = DetectedEntity(
        analysis_id=analysis.id,
        entity_type=custom_in.entity_type or "CUSTOM_USER_DESIGNATED",
        category=custom_in.category or "Confidential",
        text=target_text,
        masked_value=masked,
        start_char=0,
        end_char=len(target_text),
        page_number=custom_in.page_number or 1,
        confidence=1.0,
        severity=custom_in.severity or "HIGH",
        detection_method="USER_CUSTOM_DESIGNATION",
        explanation="Custom sensitive region added manually by operator.",
        is_custom=True
    )
    db.add(entity)
    await db.flush()

    # Recompute risk score over all entities in this analysis
    all_ents_res = await db.execute(
        select(DetectedEntity).where(DetectedEntity.analysis_id == analysis.id)
    )
    all_entities = all_ents_res.scalars().all()
    entities_for_scorer = [
        {
            "severity": e.severity,
            "category": e.category,
            "confidence": e.confidence,
            "entity_type": e.entity_type
        }
        for e in all_entities
    ]
    new_score, new_level, new_breakdown = calculate_privacy_risk_score(entities_for_scorer)
    cat_breakdown = {}
    for e in all_entities:
        c = e.category or "Other"
        cat_breakdown[c] = cat_breakdown.get(c, 0) + 1

    analysis.risk_score = new_score
    analysis.risk_level = new_level
    analysis.risk_breakdown = new_breakdown
    analysis.category_breakdown = cat_breakdown
    analysis.total_entities = len(all_entities)

    await db.commit()
    await db.refresh(entity)

    await AuditService.log_event(
        db,
        action="CUSTOM_ENTITY_ADDED",
        user_id="local",
        document_id=doc.id,
        details={
            "entity_type": entity.entity_type,
            "category": entity.category,
            "severity": entity.severity,
            "new_risk_score": new_score
        }
    )

    return {
        "message": "Custom entity added successfully",
        "entity_id": entity.id,
        "new_risk_score": new_score,
        "new_risk_level": new_level,
        "total_entities": analysis.total_entities
    }
