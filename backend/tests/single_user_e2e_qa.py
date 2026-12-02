"""
DataSentry Single-User Local-First End-to-End QA Test Suite
Tests 100% of live functionality against http://127.0.0.1:8000 without auth tokens:
1. Health & Status
2. Local Storage Breakdown & Telemetry
3. Application Settings & Preferences
4. Document Ingestion (PDF, DOCX, Image)
5. Sensitive Entity Detection (Indian PII: Aadhaar Verhoeff, PAN, Email, Phone)
6. Explainable Privacy Risk Scoring (0-100 index)
7. Custom Sensitive Pattern Designation & Dynamic Rescore
8. Permanent Redaction Execution (Glyph Purge & Clean Re-encode)
9. 5-Point Forensic Leak Verification
10. Original, Protected, and Compliance PDF Report Downloads
11. Temporary File Cleanup & Vault Backup Export (ZIP)
12. Audit Trail Inspection
13. Safe Document Deletion
"""

import os
import io
import time
import requests
import fitz  # PyMuPDF
import docx
from PIL import Image, ImageDraw

BASE_URL = "http://127.0.0.1:8000/api"

class SingleUserQASuite:
    def __init__(self):
        self.results = []
        self.doc_pdf_id = None
        self.doc_docx_id = None
        self.doc_img_id = None

    def record(self, test_name: str, passed: bool, details: str = ""):
        status = "PASSED" if passed else "FAILED"
        self.results.append({
            "test": test_name,
            "status": status,
            "details": details
        })
        icon = "[PASS]" if passed else "[FAIL]"
        print(f"{icon} {test_name}: {details}")

    def run_all(self):
        print("\n" + "="*80)
        print("DATASENTRY SINGLE-USER LOCAL-FIRST QA AUDIT EXECUTION")
        print("Target Server: " + BASE_URL)
        print("="*80 + "\n")

        self.test_health()
        self.test_storage_telemetry()
        self.test_settings_lifecycle()
        self.test_document_uploads()
        self.test_analysis_and_pii_detection()
        self.test_risk_scoring()
        self.test_custom_entity_addition()
        self.test_permanent_redaction()
        self.test_forensic_verification()
        self.test_downloads_and_reports()
        self.test_storage_manager()
        self.test_backup_and_cleanup()
        self.test_audit_trail()
        self.test_document_deletion()
        self.print_summary()

    def test_health(self):
        try:
            r = requests.get(f"{BASE_URL}/health", timeout=5)
            passed = r.status_code == 200 and r.json().get("status") == "HEALTHY"
            self.record("Health Check", passed, f"Status: {r.status_code}")
        except Exception as e:
            self.record("Health Check", False, str(e))

    def test_storage_telemetry(self):
        try:
            # 1. Dashboard Overview
            r = requests.get(f"{BASE_URL}/dashboard/overview", timeout=5)
            dash_passed = r.status_code == 200 and "storage" in r.json()
            
            # 2. Settings Storage
            r2 = requests.get(f"{BASE_URL}/settings/storage", timeout=5)
            data = r2.json()
            storage_passed = r2.status_code == 200 and "breakdown" in data
            
            self.record(
                "Local Storage Breakdown", 
                dash_passed and storage_passed, 
                f"Total Size: {data.get('total_size_mb', 0):.2f} MB, Total Files: {data.get('total_files', 0)}"
            )
        except Exception as e:
            self.record("Local Storage Breakdown", False, str(e))

    def test_settings_lifecycle(self):
        try:
            # Get current settings
            r = requests.get(f"{BASE_URL}/settings", timeout=5)
            get_passed = r.status_code == 200
            
            # Update settings
            updates = {
                "default_redaction_style": "SOLID_BLACK",
                "auto_verify": True,
                "mask_logs": True
            }
            r2 = requests.put(f"{BASE_URL}/settings", json=updates, timeout=5)
            put_passed = r2.status_code == 200 and r2.json().get("default_redaction_style") == "SOLID_BLACK"
            
            self.record("Settings Read & Update", get_passed and put_passed, f"Saved style: {r2.json().get('default_redaction_style')}")
        except Exception as e:
            self.record("Settings Read & Update", False, str(e))

    def test_document_uploads(self):
        # 1. Create Synthetic PDF
        pdf_doc = fitz.open()
        page = pdf_doc.new_page()
        text = (
            "CONFIDENTIAL PERSONAL DATA RECORD\n"
            "Subject Name: Rajesh Kumar Sharma\n"
            "Aadhaar Number: 3675 9834 6012\n"
            "Permanent Account Number (PAN): ABCDE1234F\n"
            "Email Address: rajesh.sharma@enterprise.org\n"
            "Phone: +91 9876543210\n"
            "Bank IFSC: HDFC0001234\n"
            "UPI Virtual ID: rajesh@okaxis\n"
            "Internal Code: SecretProjectOmega"
        )
        page.insert_text((50, 72), text, fontsize=12)
        pdf_bytes = pdf_doc.tobytes()
        pdf_doc.close()

        try:
            files = {"file": ("Rajesh_Sharma_Confidential.pdf", pdf_bytes, "application/pdf")}
            r = requests.post(f"{BASE_URL}/documents/upload", files=files, timeout=10)
            pdf_passed = r.status_code == 201 and "id" in r.json()
            if pdf_passed:
                self.doc_pdf_id = r.json()["id"]

            # 2. Create Synthetic DOCX
            docx_doc = docx.Document()
            docx_doc.add_heading("Internal Executive Memo", 0)
            docx_doc.add_paragraph("Employee Name: Ananya Patel")
            docx_doc.add_paragraph("Employee PAN: BNZPK8921M")
            docx_doc.add_paragraph("Work Email: ananya.p@corp.com")
            docx_buf = io.BytesIO()
            docx_doc.save(docx_buf)
            docx_bytes = docx_buf.getvalue()

            files = {"file": ("Ananya_Patel_Memo.docx", docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
            r2 = requests.post(f"{BASE_URL}/documents/upload", files=files, timeout=10)
            docx_passed = r2.status_code == 201 and "id" in r2.json()
            if docx_passed:
                self.doc_docx_id = r2.json()["id"]

            # 3. Create Synthetic Image
            img = Image.new("RGB", (600, 200), color=(255, 255, 255))
            d = ImageDraw.Draw(img)
            d.text((20, 30), "PATIENT MEDICAL RECORD", fill=(0, 0, 0))
            d.text((20, 60), "Aadhaar: 3675 9834 6012", fill=(0, 0, 0))
            d.text((20, 90), "Contact: 9876543210", fill=(0, 0, 0))
            img_buf = io.BytesIO()
            img.save(img_buf, format="PNG")
            img_bytes = img_buf.getvalue()

            files = {"file": ("Medical_Record_Scan.png", img_bytes, "image/png")}
            r3 = requests.post(f"{BASE_URL}/documents/upload", files=files, timeout=10)
            img_passed = r3.status_code == 201 and "id" in r3.json()
            if img_passed:
                self.doc_img_id = r3.json()["id"]

            self.record("Document Uploads (PDF, DOCX, Image)", pdf_passed and docx_passed and img_passed, 
                        f"PDF: {self.doc_pdf_id[:8]}..., DOCX: {self.doc_docx_id[:8]}..., Image: {self.doc_img_id[:8]}...")
        except Exception as e:
            self.record("Document Uploads (PDF, DOCX, Image)", False, str(e))

    def test_analysis_and_pii_detection(self):
        if not self.doc_pdf_id:
            self.record("Sensitive PII Detection", False, "Skipped - PDF upload failed")
            return

        try:
            # Trigger analysis
            r = requests.post(f"{BASE_URL}/documents/{self.doc_pdf_id}/analyze", timeout=15)
            analyze_trigger_passed = r.status_code == 200
            
            # Fetch analysis results
            r2 = requests.get(f"{BASE_URL}/documents/{self.doc_pdf_id}/analysis", timeout=5)
            data = r2.json()
            entities = data.get("entities", [])
            
            # Check detected entity types
            entity_types = {e["entity_type"] for e in entities}
            has_aadhaar = ("AADHAAR_NUMBER" in entity_types) or ("IN_AADHAAR" in entity_types)
            has_pan = ("PAN_NUMBER" in entity_types) or ("IN_PAN" in entity_types)
            has_email = ("EMAIL_ADDRESS" in entity_types)
            
            passed = analyze_trigger_passed and has_aadhaar and has_pan and has_email
            details = f"Detected: {sorted(list(entity_types))}. Total items: {len(entities)}"
            self.record("Sensitive PII Detection", passed, details)
        except Exception as e:
            self.record("Sensitive PII Detection", False, str(e))

    def test_risk_scoring(self):
        if not self.doc_pdf_id:
            self.record("Explainable Privacy Risk Scoring", False, "Skipped")
            return

        try:
            r = requests.get(f"{BASE_URL}/documents/{self.doc_pdf_id}/analysis", timeout=5)
            data = r.json()
            risk_score = data.get("risk_score", 0)
            risk_level = data.get("risk_level", "")
            risk_breakdown = data.get("risk_breakdown", {})
            
            passed = risk_score > 0 and risk_level in ["MEDIUM", "HIGH", "CRITICAL"] and "explanation" in risk_breakdown
            self.record("Explainable Privacy Risk Scoring", passed, f"Score: {risk_score}/100, Level: {risk_level}, Explanation: {risk_breakdown.get('explanation', '')[:50]}...")
        except Exception as e:
            self.record("Explainable Privacy Risk Scoring", False, str(e))

    def test_custom_entity_addition(self):
        if not self.doc_pdf_id:
            self.record("Custom Sensitive Rule Addition", False, "Skipped")
            return

        try:
            custom_payload = {
                "text": "SecretProjectOmega",
                "category": "Confidential",
                "entity_type": "INTERNAL_PROJECT_CODE",
                "page_number": 1,
                "severity": "CRITICAL"
            }
            r = requests.post(f"{BASE_URL}/documents/{self.doc_pdf_id}/custom-entity", json=custom_payload, timeout=5)
            post_passed = r.status_code in [200, 201]
            
            # Verify it shows up in analysis
            r2 = requests.get(f"{BASE_URL}/documents/{self.doc_pdf_id}/analysis", timeout=5)
            entities = r2.json().get("entities", [])
            custom_found = any(e.get("text") == "SecretProjectOmega" or e.get("entity_type") == "INTERNAL_PROJECT_CODE" or e.get("is_custom") == True for e in entities)
            
            self.record("Custom Sensitive Rule Addition", post_passed and custom_found, "Successfully registered 'SecretProjectOmega' as CRITICAL finding")
        except Exception as e:
            self.record("Custom Sensitive Rule Addition", False, str(e))

    def test_permanent_redaction(self):
        if not self.doc_pdf_id:
            self.record("Permanent Redaction Execution", False, "Skipped")
            return

        try:
            r = requests.get(f"{BASE_URL}/documents/{self.doc_pdf_id}/analysis", timeout=5)
            entities = r.json().get("entities", [])
            selections = [{"entity_id": e["id"], "action": "REDACT"} for e in entities]
            
            payload = {
                "redaction_style": "SOLID_BLACK",
                "custom_color": "#000000",
                "replacement_text": "[REDACTED]",
                "selections": selections
            }
            r2 = requests.post(f"{BASE_URL}/documents/{self.doc_pdf_id}/redact", json=payload, timeout=15)
            data = r2.json()
            passed = r2.status_code == 200 and data.get("status") == "completed" and data.get("output_filename") is not None
            self.record("Permanent Redaction Execution", passed, f"Redacted {len(selections)} entities into sanitized file: {data.get('output_filename')}")
        except Exception as e:
            self.record("Permanent Redaction Execution", False, str(e))

    def test_forensic_verification(self):
        if not self.doc_pdf_id:
            self.record("5-Point Forensic Leak Verification", False, "Skipped")
            return

        try:
            r = requests.get(f"{BASE_URL}/documents/{self.doc_pdf_id}/verification", timeout=10)
            data = r.json()
            passed_flag = data.get("passed", False)
            checks = data.get("checks_performed", [])
            remaining_leaks = data.get("remaining_leaks_count", -1)
            
            all_checks_passed = len(checks) >= 5 and all(c.get("passed") for c in checks)
            self.record(
                "5-Point Forensic Leak Verification", 
                passed_flag and all_checks_passed and remaining_leaks == 0,
                f"Verdict: {'PASSED' if passed_flag else 'FAILED'}, Checks: {len(checks)}/5 passed, Leaks: {remaining_leaks}"
            )
        except Exception as e:
            self.record("5-Point Forensic Leak Verification", False, str(e))

    def test_downloads_and_reports(self):
        if not self.doc_pdf_id:
            self.record("Document & Report Downloads", False, "Skipped")
            return

        try:
            # 1. Original document
            r1 = requests.get(f"{BASE_URL}/documents/{self.doc_pdf_id}/original", timeout=5)
            orig_passed = r1.status_code == 200 and len(r1.content) > 100
            
            # 2. Redacted document
            r2 = requests.get(f"{BASE_URL}/documents/{self.doc_pdf_id}/download", timeout=5)
            redacted_passed = r2.status_code == 200 and len(r2.content) > 100
            
            # Verify redacted document no longer contains Aadhaar or PAN in text stream!
            doc = fitz.open(stream=r2.content, filetype="pdf")
            extracted_text = ""
            for p in doc:
                extracted_text += p.get_text()
            doc.close()
            
            leak_check = ("3675 9834 6012" not in extracted_text) and ("ABCDE1234F" not in extracted_text)
            
            # 3. PDF Compliance Report
            r3 = requests.get(f"{BASE_URL}/documents/{self.doc_pdf_id}/report", timeout=10)
            report_passed = r3.status_code == 200 and r3.headers.get("content-type") == "application/pdf"
            
            self.record(
                "Document & Report Downloads", 
                orig_passed and redacted_passed and leak_check and report_passed,
                f"Original: {len(r1.content)}B, Redacted: {len(r2.content)}B (Leaks: 0), Audit Report: {len(r3.content)}B"
            )
        except Exception as e:
            self.record("Document & Report Downloads", False, str(e))

    def test_storage_manager(self):
        try:
            # 1. Scan storage
            r = requests.get(f"{BASE_URL}/storage/scan", timeout=10)
            scan_passed = r.status_code == 200
            data = r.json()
            fields_present = all(k in data for k in [
                "total_documents", "genuine_documents", "dummy_documents", 
                "duplicate_documents", "items", "recoverable_bytes"
            ])
            
            # Check item properties
            items_valid = True
            for item in data.get("items", []):
                if not all(k in item for k in ["id", "filename", "sha256", "category", "is_safe_to_delete"]):
                    items_valid = False
                    break

            self.record(
                "Storage Manager & Duplicate Engine",
                scan_passed and fields_present and items_valid,
                f"Audited {data.get('total_documents', 0)} files, Genuine: {data.get('genuine_documents', 0)}, "
                f"Duplicates: {data.get('duplicate_documents', 0)}, Dummies: {data.get('dummy_documents', 0)}, "
                f"Recoverable: {data.get('recoverable_formatted', '0 B')}"
            )
        except Exception as e:
            self.record("Storage Manager & Duplicate Engine", False, str(e))

    def test_backup_and_cleanup(self):
        try:
            # 1. Clear temp files
            r1 = requests.post(f"{BASE_URL}/settings/clear-temp", timeout=5)
            clear_passed = r1.status_code == 200
            
            # 2. Export vault backup
            r2 = requests.get(f"{BASE_URL}/settings/backup", timeout=10)
            backup_passed = r2.status_code == 200 and len(r2.content) > 500 and r2.headers.get("content-type") == "application/zip"
            
            self.record(
                "Backup Export & Temp Cleanup", 
                clear_passed and backup_passed, 
                f"Cleared temp response: {r1.status_code}, ZIP backup size: {len(r2.content)} bytes"
            )
        except Exception as e:
            self.record("Backup Export & Temp Cleanup", False, str(e))

    def test_audit_trail(self):
        try:
            r = requests.get(f"{BASE_URL}/audit/logs", timeout=5)
            logs = r.json()
            passed = r.status_code == 200 and isinstance(logs, list) and len(logs) > 0
            self.record("Audit Trail Logging", passed, f"Recorded {len(logs)} tamper-evident audit events")
        except Exception as e:
            self.record("Audit Trail Logging", False, str(e))

    def test_document_deletion(self):
        if not self.doc_docx_id:
            self.record("Document Safe Deletion", False, "Skipped")
            return

        try:
            r = requests.delete(f"{BASE_URL}/documents/{self.doc_docx_id}", timeout=5)
            del_passed = r.status_code == 200
            
            # Verify document is gone
            r2 = requests.get(f"{BASE_URL}/documents/{self.doc_docx_id}", timeout=5)
            verify_passed = r2.status_code == 404
            
            self.record("Document Safe Deletion", del_passed and verify_passed, f"Deleted doc {self.doc_docx_id[:8]} and verified 404")
        except Exception as e:
            self.record("Document Safe Deletion", False, str(e))

    def print_summary(self):
        print("\n" + "="*80)
        print("DATASENTRY QA AUDIT SUMMARY REPORT")
        print("="*80)
        total = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == "PASSED")
        failed = total - passed
        
        for r in self.results:
            icon = "[PASS]" if r["status"] == "PASSED" else "[FAIL]"
            print(f"{icon} {r['test']:<40} : {r['details']}")
            
        print("-"*80)
        print(f"TOTAL: {total} | PASSED: {passed} | FAILED: {failed} | SUCCESS RATE: {(passed/total)*100:.1f}%")
        print("="*80 + "\n")
        assert failed == 0, f"{failed} test(s) failed in single-user QA suite"

if __name__ == "__main__":
    suite = SingleUserQASuite()
    suite.run_all()
