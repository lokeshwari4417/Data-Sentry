import os
import io
import fitz
import docx
import zipfile
import pytest
from app.redaction.engine import PermanentRedactionEngine
from app.verification.verifier import RedactionVerifier

def test_permanent_pdf_redaction_and_verification(tmp_path):
    # 1. Create a synthetic test PDF containing sensitive text, link URI, and metadata
    pdf_path = str(tmp_path / "sample_source.pdf")
    doc = fitz.open()
    page = doc.new_page()
    sensitive_pan = "ABCPE1234F"
    sensitive_email = "confidential.test@example.com"
    page.insert_text((50, 72), f"Identity Record: PAN is {sensitive_pan} and email is {sensitive_email}")
    
    # Add a link annotation whose URI contains the sensitive email
    link_rect = fitz.Rect(50, 80, 200, 95)
    page.insert_link({
        "kind": fitz.LINK_URI,
        "from": link_rect,
        "uri": f"mailto:{sensitive_email}"
    })

    # Set metadata containing sensitive string
    doc.set_metadata({
        "title": "Confidential Report for ABCPE1234F",
        "author": sensitive_email
    })
    doc.save(pdf_path)
    doc.close()

    # Verify sensitive text and link currently exist in source PDF
    source_doc = fitz.open(pdf_path)
    assert sensitive_pan in source_doc[0].get_text()
    assert sensitive_email in source_doc.metadata["author"]
    source_doc.close()

    # 2. Perform Permanent Redaction
    redacted_pdf_path = str(tmp_path / "sample_redacted.pdf")
    targets = [
        {"text": sensitive_pan, "page_number": 1, "category": "Financial"},
        {"text": sensitive_email, "page_number": 1, "category": "Personal"},
    ]

    redact_result = PermanentRedactionEngine.redact_document(
        input_path=pdf_path,
        output_path=redacted_pdf_path,
        file_type="pdf",
        target_entities=targets,
        redaction_style="SOLID_BLACK"
    )
    assert redact_result["status"] == "COMPLETED"

    # 3. Prove original sensitive text is physically purged from text layer upon reopening
    redacted_doc = fitz.open(redacted_pdf_path)
    extracted_text = redacted_doc[0].get_text()
    meta = redacted_doc.metadata

    # Verification of text layer elimination
    assert sensitive_pan not in extracted_text
    assert sensitive_email not in extracted_text

    # Verification of metadata sanitization
    assert sensitive_pan not in str(meta)
    assert sensitive_email not in str(meta)

    # Verification of link annotation removal
    links = redacted_doc[0].get_links()
    for lk in links:
        assert sensitive_email not in lk.get("uri", "")

    redacted_doc.close()

    # 4. Run Forensic Verification
    verif_result = RedactionVerifier.verify(
        file_path=redacted_pdf_path,
        file_type="pdf",
        redacted_entities=targets
    )
    assert verif_result["passed"] is True
    assert verif_result["remaining_leaks_count"] == 0

def test_permanent_docx_redaction_and_verification(tmp_path):
    # 1. Create a synthetic DOCX file with body, header, footer, and tables
    docx_path = str(tmp_path / "sample_source.docx")
    d = docx.Document()
    sensitive_secret = "sk-live-secretkey12345"
    sensitive_pan = "AAACC9999F"

    # Add header
    section = d.sections[0]
    section.header.paragraphs[0].text = f"Header Classification: {sensitive_pan}"
    section.footer.paragraphs[0].text = "Confidential internal report footer"

    # Add body paragraph and table
    d.add_paragraph(f"Authorization: Token is {sensitive_secret}")
    table = d.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Account Holder"
    table.rows[0].cells[1].text = f"Tax ID: {sensitive_pan}"
    d.save(docx_path)

    # 2. Permanent Redaction
    redacted_docx_path = str(tmp_path / "sample_redacted.docx")
    targets = [
        {"text": sensitive_secret, "category": "Confidential"},
        {"text": sensitive_pan, "category": "Financial"}
    ]

    res = PermanentRedactionEngine.redact_document(
        input_path=docx_path,
        output_path=redacted_docx_path,
        file_type="docx",
        target_entities=targets,
        redaction_style="TEXT_REDACTED"
    )
    assert res["status"] == "COMPLETED"

    # 3. Direct raw ZIP OpenXML inspection
    with zipfile.ZipFile(redacted_docx_path, "r") as z:
        doc_xml = z.read("word/document.xml").decode("utf-8")
        header_xml = z.read("word/header1.xml").decode("utf-8")
        assert sensitive_secret not in doc_xml
        assert sensitive_pan not in doc_xml
        assert sensitive_pan not in header_xml

    # 4. Run Forensic Verifier
    verif = RedactionVerifier.verify(
        file_path=redacted_docx_path,
        file_type="docx",
        redacted_entities=targets
    )
    assert verif["passed"] is True
    assert verif["remaining_leaks_count"] == 0

def test_strict_safety_rule_never_mark_safe_if_leaks_exist(tmp_path):
    """
    CRITICAL FORENSIC REQUIREMENT:
    Proves that if an unredacted or partially leaking document is verified,
    the verifier NEVER marks it safe (passed must be False).
    """
    leaking_pdf_path = str(tmp_path / "leaking_doc.pdf")
    doc = fitz.open()
    page = doc.new_page()
    secret_pan = "XYZPE5555M"
    page.insert_text((50, 72), f"Unredacted sensitive PAN: {secret_pan}")
    doc.save(leaking_pdf_path)
    doc.close()

    # Verify against target that was NOT removed
    targets = [{"text": secret_pan, "category": "Financial", "page_number": 1}]
    verif = RedactionVerifier.verify(
        file_path=leaking_pdf_path,
        file_type="pdf",
        redacted_entities=targets
    )

    # Must FAIL
    assert verif["passed"] is False
    assert verif["remaining_leaks_count"] > 0
    assert any(l["leak_type"] == "TEXT_LAYER_EXPOSURE" for l in verif["details"]["leaks"])
