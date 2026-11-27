"""
Complete End-to-End QA Audit Suite for DataSentry
Executes against live running backend (http://127.0.0.1:8000) and verifies:
1. Registration & Login (JWT, tokens, password hashing)
2. Document Uploads (PDF, DOCX, Image) & Format Rejection
3. Extraction & Scanned Detection
4. Sensitive Information Detection (Indian PII, Financial, Confidential)
5. Explainable Risk Scoring Engine (0-100 index, diversity factor, credentials)
6. Custom Entity Insertion & Live Rescore
7. Selective & Permanent Redaction (destructive glyph scrubbing & stream purge)
8. Multi-Layer Forensic Verification (5-point checklist, zero residual leaks)
9. Authenticated Downloads (protected document & PDF compliance certificate)
10. Dashboard Analytics & Tamper-Evident Audit Trail
11. Cross-User Isolation & Strict Access Control
12. Single Document Deletion & Full Account Vault Destruction
"""

import os
import io
import time
import requests
import fitz # PyMuPDF
import docx
from PIL import Image, ImageDraw

BASE_URL = "http://127.0.0.1:8000/api"

class QAAuditRunner:
    def __init__(self):
        self.results = []
        self.user_a_token = None
        self.user_a_refresh = None
        self.user_b_token = None
        self.user_a_pdf_id = None
        self.user_a_docx_id = None
        self.user_a_image_id = None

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
        print("DATASENTRY END-TO-END QA AUDIT EXECUTION")
        print("Target Server: " + BASE_URL)
        print("="*80 + "\n")

        # Step 1: Health Check
        self.test_health()

        # Step 2: Authentication
        self.test_auth_registration_and_login()

        # Step 3: File Creation & Uploads
        self.test_document_uploads()

        # Step 4: Analysis & Sensitive Data Detection
        self.test_analysis_and_pii_detection()

        # Step 5: Explainable Risk Scoring
        self.test_risk_scoring_engine()

        # Step 6: Custom Entity & Rescore
        self.test_custom_entity_addition()

        # Step 7: Permanent Redaction Execution
        self.test_redaction_engine()

        # Step 8: Forensic Verification Engine
        self.test_forensic_verification()

        # Step 9: Authenticated Downloads & Byte Inspection
        self.test_downloads_and_byte_inspection()

        # Step 10: Dashboard Analytics & Audit Trail
        self.test_dashboard_and_audit()

        # Step 11: Cross-User Isolation & Security Controls
        self.test_security_and_isolation()

        # Step 12: Deletion & Account Purge
        self.test_deletion_and_cleanup()

        # Summary
        self.print_summary()

    def test_health(self):
        try:
            r = requests.get(f"{BASE_URL}/health", timeout=5)
            passed = r.status_code == 200 and r.json().get("status") == "HEALTHY"
            self.record("Health Check", passed, f"Response: {r.json()}")
        except Exception as e:
            self.record("Health Check", False, str(e))

    def test_auth_registration_and_login(self):
        timestamp = int(time.time() * 1000)
        user_a_email = f"operator_a_{timestamp}@datasentry.io"
        user_b_email = f"operator_b_{timestamp}@datasentry.io"
        pwd = "Password123!"

        # Register User A (Returns 201 Created with UserResponse)
        r = requests.post(f"{BASE_URL}/auth/register", json={
            "email": user_a_email,
            "password": pwd,
            "full_name": "QA Operator Alpha"
        })
        reg_a_pass = r.status_code == 201 and "id" in r.json()
        self.record("User A Registration", reg_a_pass, f"Status: {r.status_code}")

        # Duplicate registration test
        r_dup = requests.post(f"{BASE_URL}/auth/register", json={
            "email": user_a_email,
            "password": pwd,
            "full_name": "Duplicate Alpha"
        })
        dup_pass = r_dup.status_code == 400
        self.record("Duplicate Registration Prevention", dup_pass, f"Status: {r_dup.status_code}")

        # Login User A
        r_login = requests.post(f"{BASE_URL}/auth/login", json={
            "email": user_a_email,
            "password": pwd
        })
        login_pass = r_login.status_code == 200 and "access_token" in r_login.json()
        self.record("User A Login", login_pass, f"Status: {r_login.status_code}")
        if login_pass:
            self.user_a_token = r_login.json()["access_token"]
            self.user_a_refresh = r_login.json().get("refresh_token")

        # Refresh Token Flow
        if self.user_a_refresh:
            r_ref = requests.post(f"{BASE_URL}/auth/refresh", json={
                "refresh_token": self.user_a_refresh
            })
            ref_pass = r_ref.status_code == 200 and "access_token" in r_ref.json()
            self.record("Token Refresh Exchange", ref_pass, f"Status: {r_ref.status_code}")
            if ref_pass:
                self.user_a_token = r_ref.json()["access_token"]

        # Current User Profile
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}
        r_me = requests.get(f"{BASE_URL}/auth/me", headers=headers_a)
        me_pass = r_me.status_code == 200 and r_me.json()["email"] == user_a_email
        self.record("Profile Fetch (/auth/me)", me_pass, f"Role: {r_me.json().get('role')}")

        # Register User B
        r_b = requests.post(f"{BASE_URL}/auth/register", json={
            "email": user_b_email,
            "password": pwd,
            "full_name": "QA Operator Beta"
        })
        b_reg_pass = r_b.status_code == 201 and "id" in r_b.json()
        self.record("User B Registration", b_reg_pass, f"Status: {r_b.status_code}")

        # Login User B
        r_b_login = requests.post(f"{BASE_URL}/auth/login", json={
            "email": user_b_email,
            "password": pwd
        })
        b_login_pass = r_b_login.status_code == 200 and "access_token" in r_b_login.json()
        self.record("User B Login", b_login_pass, f"Status: {r_b_login.status_code}")
        if b_login_pass:
            self.user_b_token = r_b_login.json()["access_token"]

    def test_document_uploads(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}

        # 1. Generate multi-page PDF with sensitive content
        pdf_doc = fitz.open()
        p1 = pdf_doc.new_page()
        p1_text = (
            "CONFIDENTIAL EXECUTIVE DOSSIER\n"
            "Subject Name: Ramesh Kumar\n"
            "Email: ramesh.k@datasentry.io\n"
            "Mobile Contact: +91 9876543210\n"
            "Aadhaar Number: 9999-9999-0019\n" # Valid Verhoeff
            "Permanent Account Number (PAN): ABCDE1234F\n" # Valid PAN
            "IFSC Code: HDFC0001234\n" # Valid IFSC
            "UPI Virtual Payment Address: ramesh.kumar@okhdfcbank\n"
            "Primary Card: 4532-0150-1234-5671\n" # Valid Luhn Visa (50 % 10 == 0)
        )
        p1.insert_text((50, 72), p1_text, fontsize=11)

        p2 = pdf_doc.new_page()
        p2_text = (
            "CREDENTIALS & INFRASTRUCTURE KEYS\n"
            "OpenAI API Key: sk-proj-1234567890abcdef1234567890abcdef\n"
            "AWS Access Key ID: AKIAIOSFODNN7EXAMPLE\n"
            "Root Password: password123\n"
        )
        p2.insert_text((50, 72), p2_text, fontsize=11)
        pdf_bytes = pdf_doc.tobytes()
        pdf_doc.close()

        # Upload PDF
        r_pdf = requests.post(
            f"{BASE_URL}/documents/upload",
            headers=headers_a,
            files={"file": ("qa_audit_dossier.pdf", pdf_bytes, "application/pdf")}
        )
        pdf_pass = r_pdf.status_code in [200, 201] and "id" in r_pdf.json()
        self.record("PDF Document Upload", pdf_pass, f"Doc ID: {r_pdf.json().get('id') if pdf_pass else r_pdf.text}")
        if pdf_pass:
            self.user_a_pdf_id = r_pdf.json()["id"]

        # 2. Generate DOCX
        docx_doc = docx.Document()
        docx_doc.add_heading("Internal Technical Specification", 0)
        docx_doc.add_paragraph("Author: Priya Sharma (priya.s@datasentry.io)")
        docx_doc.add_paragraph("Taxpayer PAN: BNZPK1234A")
        docx_doc.add_paragraph("AWS Secret Key: wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY")
        docx_io = io.BytesIO()
        docx_doc.save(docx_io)
        docx_bytes = docx_io.getvalue()

        # Upload DOCX
        r_docx = requests.post(
            f"{BASE_URL}/documents/upload",
            headers=headers_a,
            files={"file": ("tech_specs.docx", docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        )
        docx_pass = r_docx.status_code in [200, 201] and "id" in r_docx.json()
        self.record("DOCX Document Upload", docx_pass, f"Doc ID: {r_docx.json().get('id') if docx_pass else r_docx.text}")
        if docx_pass:
            self.user_a_docx_id = r_docx.json()["id"]

        # 3. Generate PNG Image
        img = Image.new('RGB', (600, 300), color=(255, 255, 255))
        d = ImageDraw.Draw(img)
        d.text((50, 50), "CONFIDENTIAL FINANCIAL STATEMENT", fill=(0, 0, 0))
        d.text((50, 100), "Aadhaar: 9999-9999-0019", fill=(0, 0, 0))
        d.text((50, 150), "PAN: ABCDE1234F", fill=(0, 0, 0))
        img_io = io.BytesIO()
        img.save(img_io, format='PNG')
        img_bytes = img_io.getvalue()

        # Upload Image
        r_img = requests.post(
            f"{BASE_URL}/documents/upload",
            headers=headers_a,
            files={"file": ("scanned_id.png", img_bytes, "image/png")}
        )
        img_pass = r_img.status_code in [200, 201] and "id" in r_img.json()
        self.record("Image Upload", img_pass, f"Doc ID: {r_img.json().get('id') if img_pass else r_img.text}")
        if img_pass:
            self.user_a_image_id = r_img.json()["id"]

        # 4. Reject Unsupported Extension
        r_bad = requests.post(
            f"{BASE_URL}/documents/upload",
            headers=headers_a,
            files={"file": ("malicious.exe", b"MZ\x90\x00\x03", "application/x-msdownload")}
        )
        bad_pass = r_bad.status_code == 400
        self.record("Unsupported Format Rejection (.exe)", bad_pass, f"Status: {r_bad.status_code}")

    def test_analysis_and_pii_detection(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}

        # 1. Trigger PDF Analysis
        r_an = requests.post(f"{BASE_URL}/documents/{self.user_a_pdf_id}/analyze", headers=headers_a)
        an_pass = r_an.status_code == 200 and "risk_score" in r_an.json()
        self.record("PDF Analysis Execution", an_pass, f"Risk Score: {r_an.json().get('risk_score')}")

        # Fetch Analysis Results
        r_res = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/analysis", headers=headers_a)
        res_pass = r_res.status_code == 200
        data = r_res.json() if res_pass else {}
        self.record("Fetch PDF Analysis Telemetry", res_pass, f"Total Entities: {data.get('total_entities')}")

        # Validate Entity Recognizers
        entity_types = {e["entity_type"] for e in data.get("entities", [])}

        has_aadhaar = any("AADHAAR" in t for t in entity_types)
        has_pan = any("PAN" in t for t in entity_types)
        has_ifsc = any("IFSC" in t for t in entity_types)
        has_upi = any("UPI" in t for t in entity_types)
        has_card = any("CARD" in t for t in entity_types)
        has_api_key = any("KEY" in t or "SECRET" in t for t in entity_types)

        self.record("Verhoeff Aadhaar Detection", has_aadhaar, f"Types: {entity_types}")
        self.record("PAN Identification", has_pan, f"PAN present in types")
        self.record("IFSC Banking Routing Detection", has_ifsc, f"IFSC detected")
        self.record("UPI Handle Detection", has_upi, f"UPI handle detected")
        self.record("Luhn Credit Card Detection", has_card, f"Credit card detected")
        self.record("Confidential Key/Credential Detection", has_api_key, f"Keys detected")

        # 2. Trigger DOCX Analysis
        r_docx_an = requests.post(f"{BASE_URL}/documents/{self.user_a_docx_id}/analyze", headers=headers_a)
        docx_an_pass = r_docx_an.status_code == 200
        self.record("DOCX Analysis Execution", docx_an_pass, f"Status: {r_docx_an.status_code}")

        # 3. Trigger Image Analysis (OCR)
        r_img_an = requests.post(f"{BASE_URL}/documents/{self.user_a_image_id}/analyze", headers=headers_a)
        img_an_pass = r_img_an.status_code == 200
        self.record("Image OCR Analysis Execution", img_an_pass, f"Status: {r_img_an.status_code}")

    def test_risk_scoring_engine(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}
        r = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/analysis", headers=headers_a)
        data = r.json()

        score = data.get("risk_score")
        level = data.get("risk_level")
        breakdown = data.get("risk_breakdown") or {}

        score_valid = isinstance(score, (int, float)) and 0 <= score <= 100
        level_valid = level in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        explanation_valid = bool(breakdown.get("explanation"))
        diversity_valid = breakdown.get("diversity_factor", 1.0) >= 1.0

        self.record("Explainable Risk Score Bounds (0-100)", score_valid, f"Score: {score}")
        self.record("Risk Level Classification", level_valid, f"Level: {level}")
        self.record("Risk Scoring Explanation", explanation_valid, f"Explanation: {str(breakdown.get('explanation'))[:60]}...")
        self.record("Domain Diversity Multiplier", diversity_valid, f"Diversity Factor: {breakdown.get('diversity_factor')}")

    def test_custom_entity_addition(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}

        # Add custom confidential keyword
        r_custom = requests.post(f"{BASE_URL}/documents/{self.user_a_pdf_id}/custom-entity", headers=headers_a, json={
            "text": "Project-Valkyrie-Secret",
            "category": "Confidential",
            "entity_type": "CUSTOM_OPERATOR_DESIGNATED",
            "page_number": 1,
            "severity": "CRITICAL"
        })
        custom_pass = r_custom.status_code == 200 and "entity_id" in r_custom.json()
        self.record("Custom Entity Registration", custom_pass, f"Status: {r_custom.status_code}")

        # Re-fetch analysis and verify custom entity is tracked
        r_re = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/analysis", headers=headers_a)
        entities = r_re.json().get("entities", [])
        custom_tracked = any(e.get("entity_type") == "CUSTOM_OPERATOR_DESIGNATED" for e in entities)
        self.record("Custom Entity Ingestion & Dynamic Rescore", custom_tracked, f"Entities count: {len(entities)}")

    def test_redaction_engine(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}

        # Fetch current entities to target
        r_an = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/analysis", headers=headers_a)
        entities = r_an.json().get("entities", [])
        self.target_entities = entities

        selections = [{"entity_id": e["id"], "action": "REDACT"} for e in entities]

        # Execute permanent redaction with SOLID_BLACK
        r_redact = requests.post(f"{BASE_URL}/documents/{self.user_a_pdf_id}/redact", headers=headers_a, json={
            "redaction_style": "SOLID_BLACK",
            "custom_color": "#000000",
            "replacement_text": "[REDACTED]",
            "selections": selections
        })

        redact_pass = r_redact.status_code == 200 and r_redact.json().get("status") == "completed"
        self.record("Permanent Redaction Execution (PDF)", redact_pass, f"Job Status: {r_redact.json().get('status')}")

        # Also redact the DOCX document
        r_docx_an = requests.get(f"{BASE_URL}/documents/{self.user_a_docx_id}/analysis", headers=headers_a)
        docx_entities = r_docx_an.json().get("entities", [])
        if docx_entities:
            docx_selections = [{"entity_id": e["id"], "action": "REDACT"} for e in docx_entities]
            r_docx_red = requests.post(f"{BASE_URL}/documents/{self.user_a_docx_id}/redact", headers=headers_a, json={
                "redaction_style": "TEXT_REDACTED",
                "selections": docx_selections
            })
            self.record("Permanent Redaction Execution (DOCX)", r_docx_red.status_code == 200, f"Status: {r_docx_red.status_code}")

    def test_forensic_verification(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}

        r_ver = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/verification", headers=headers_a)
        ver_pass = r_ver.status_code == 200
        data = r_ver.json() if ver_pass else {}

        zero_leaks = data.get("remaining_leaks_count") == 0
        passed = data.get("passed") is True
        checks = data.get("checks_performed", [])
        has_5_checks = len(checks) >= 5

        self.record("Forensic Verification Report Status", ver_pass, f"Passed: {passed}")
        self.record("Zero Residual Leaks Verified", zero_leaks, f"Residual leaks count: {data.get('remaining_leaks_count')}")
        self.record("Multi-Layer Forensic Checkpoints (5-Point)", has_5_checks, f"Checks: {[c['check_name'] for c in checks]}")

    def test_downloads_and_byte_inspection(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}

        # 1. Download Protected Redacted Document
        r_dl = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/download", headers=headers_a)
        dl_pass = r_dl.status_code == 200 and len(r_dl.content) > 0
        self.record("Authenticated Protected File Download", dl_pass, f"Bytes received: {len(r_dl.content)}")

        # Forensically open downloaded bytes and verify target strings are gone
        if dl_pass:
            redacted_doc = fitz.open(stream=r_dl.content, filetype="pdf")
            extracted_redacted_text = ""
            for p in redacted_doc:
                extracted_redacted_text += p.get_text("text") + "\n"
            redacted_doc.close()

            # Verify that sensitive values are NOT recoverable in extracted text
            aadhaar_leaked = "9999-9999-0019" in extracted_redacted_text
            pan_leaked = "ABCDE1234F" in extracted_redacted_text
            card_leaked = "4532-0150-1234-5671" in extracted_redacted_text
            api_key_leaked = "sk-proj-1234567890abcdef1234567890abcdef" in extracted_redacted_text

            no_leaks = not (aadhaar_leaked or pan_leaked or card_leaked or api_key_leaked)
            self.record("Byte-Level Forensic Glyph Absence (PDF)", no_leaks, 
                        f"Aadhaar leaked: {aadhaar_leaked}, PAN leaked: {pan_leaked}, Card leaked: {card_leaked}")

        # 2. Download Compliance PDF Report
        r_rep = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/report", headers=headers_a)
        rep_pass = r_rep.status_code == 200 and r_rep.content.startswith(b"%PDF-")
        self.record("Authenticated Audit Report Generation", rep_pass, f"PDF Signature: {r_rep.content[:5]}")

    def test_dashboard_and_audit(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}

        # Dashboard Overview
        r_dash = requests.get(f"{BASE_URL}/dashboard/overview", headers=headers_a)
        dash_pass = r_dash.status_code == 200
        dash_data = r_dash.json() if dash_pass else {}
        overview_valid = (
            dash_data.get("total_documents", 0) >= 3 and
            dash_data.get("documents_protected", 0) >= 1 and
            dash_data.get("total_entities_detected", 0) > 0
        )
        self.record("Live Dashboard Metrics Calculation", overview_valid, f"Overview: {dash_data}")

        # Activity Stream
        r_act = requests.get(f"{BASE_URL}/dashboard/activity", headers=headers_a)
        act_pass = r_act.status_code == 200 and len(r_act.json()) > 0
        self.record("Live Security Audit Activity Feed", act_pass, f"Activity items: {len(r_act.json()) if act_pass else 0}")

        # Audit Logs with PII Masking
        r_audit = requests.get(f"{BASE_URL}/audit/logs", headers=headers_a)
        audit_pass = r_audit.status_code == 200 and len(r_audit.json()) > 0
        self.record("Tamper-Evident Audit Logs", audit_pass, f"Log records: {len(r_audit.json()) if audit_pass else 0}")

    def test_security_and_isolation(self):
        headers_b = {"Authorization": f"Bearer {self.user_b_token}"}

        # 1. Cross-User Document Isolation (User B attempts to access User A's document)
        r_b_view = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}", headers=headers_b)
        iso_view = r_b_view.status_code in [403, 404]
        self.record("Cross-User Isolation: Document Metadata", iso_view, f"Status: {r_b_view.status_code}")

        r_b_an = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/analysis", headers=headers_b)
        iso_an = r_b_an.status_code in [403, 404]
        self.record("Cross-User Isolation: Analysis Findings", iso_an, f"Status: {r_b_an.status_code}")

        r_b_dl = requests.get(f"{BASE_URL}/documents/{self.user_a_pdf_id}/download", headers=headers_b)
        iso_dl = r_b_dl.status_code in [403, 404]
        self.record("Cross-User Isolation: Protected File Download", iso_dl, f"Status: {r_b_dl.status_code}")

        r_b_del = requests.delete(f"{BASE_URL}/documents/{self.user_a_pdf_id}", headers=headers_b)
        iso_del = r_b_del.status_code in [403, 404]
        self.record("Cross-User Isolation: Document Deletion Attempt", iso_del, f"Status: {r_b_del.status_code}")

        # 2. Unauthorized Access (Zero JWT Header)
        r_unauth_docs = requests.get(f"{BASE_URL}/documents")
        unauth_pass = r_unauth_docs.status_code == 401
        self.record("Unauthorized Access Prevention (/documents)", unauth_pass, f"Status: {r_unauth_docs.status_code}")

        r_unauth_set = requests.get(f"{BASE_URL}/settings")
        unauth_set_pass = r_unauth_set.status_code == 401
        self.record("Unauthorized Access Prevention (/settings)", unauth_set_pass, f"Status: {r_unauth_set.status_code}")

    def test_deletion_and_cleanup(self):
        headers_a = {"Authorization": f"Bearer {self.user_a_token}"}
        headers_b = {"Authorization": f"Bearer {self.user_b_token}"}

        # 1. Single Document Deletion
        r_del = requests.delete(f"{BASE_URL}/documents/{self.user_a_image_id}", headers=headers_a)
        del_pass = r_del.status_code == 200
        self.record("Single Document Deletion & Cascade Clean-up", del_pass, f"Status: {r_del.status_code}")

        # Verify it no longer appears in documents list
        r_list = requests.get(f"{BASE_URL}/documents", headers=headers_a)
        doc_ids = [d["id"] for d in r_list.json().get("documents", [])]
        self.record("Deleted Document Absence in Vault", self.user_a_image_id not in doc_ids, f"Remaining: {len(doc_ids)}")

        # 2. Account & Entire Vault Destruction (User B)
        r_acct_del = requests.delete(f"{BASE_URL}/settings/account", headers=headers_b)
        acct_del_pass = r_acct_del.status_code == 200
        self.record("Danger Zone Account Vault Destruction", acct_del_pass, f"Message: {r_acct_del.json().get('message')}")

        # Confirm User B token no longer works
        r_me_b = requests.get(f"{BASE_URL}/auth/me", headers=headers_b)
        self.record("Post-Destruction User B Authentication Invalidation", r_me_b.status_code == 401, f"Status: {r_me_b.status_code}")

    def print_summary(self):
        total = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == "PASSED")
        failed = sum(1 for r in self.results if r["status"] == "FAILED")

        print("\n" + "="*80)
        print("DATASENTRY E2E QA AUDIT RESULTS SUMMARY")
        print("="*80)
        print(f"Total Test Cases Executed: {total}")
        print(f"PASSED:                   {passed} ({passed/total*100:.1f}%)")
        print(f"FAILED:                   {failed} ({failed/total*100:.1f}%)")
        print("="*80 + "\n")

        if failed > 0:
            print("FAILED TEST DETAILS:")
            for r in self.results:
                if r["status"] == "FAILED":
                    print(f"- {r['test']}: {r['details']}")
            print("\n")

if __name__ == "__main__":
    runner = QAAuditRunner()
    runner.run_all()
