import pytest
import io
import fitz
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.database import init_db

@pytest.mark.asyncio
async def test_custom_entity_rescore_and_verification_workflow():
    await init_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        email = "verifier.test@datasentry.com"
        password = "VerifySecurePass123!"

        # Register & login
        reg_res = await ac.post("/api/auth/register", json={
            "email": email,
            "password": password,
            "full_name": "Forensic Verifier"
        })
        assert reg_res.status_code in [201, 400]

        login_res = await ac.post("/api/auth/login", json={"email": email, "password": password})
        assert login_res.status_code == 200
        token = login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 1. Create PDF with sample data
        pdf_io = io.BytesIO()
        doc = fitz.open()
        p = doc.new_page()
        p.insert_text((50, 70), "Employee Record: Aadhaar number 2345 6789 0123. Email: contact@corp.in.")
        doc.save(pdf_io)
        doc.close()

        files = {"file": ("employee_file.pdf", pdf_io.getvalue(), "application/pdf")}
        upload_res = await ac.post("/api/documents/upload", headers=headers, files=files)
        assert upload_res.status_code == 201
        doc_id = upload_res.json()["id"]

        # 2. Analyze
        analyze_res = await ac.post(f"/api/documents/{doc_id}/analyze", headers=headers)
        assert analyze_res.status_code == 200
        initial_analysis = analyze_res.json()
        initial_score = initial_analysis["risk_score"]
        initial_count = initial_analysis["total_entities"]

        # 3. Add Custom Entity (Critical Severity)
        custom_res = await ac.post(f"/api/documents/{doc_id}/custom-entity", headers=headers, json={
            "entity_type": "PROPRIETARY_CODE",
            "category": "Confidential",
            "text": "PROJECT_CHRONOS_ALPHA",
            "page_number": 1,
            "severity": "CRITICAL"
        })
        assert custom_res.status_code == 200
        res_data = custom_res.json()
        assert res_data["total_entities"] == initial_count + 1
        assert res_data["new_risk_score"] >= initial_score

        # 4. Get updated analysis
        get_anal = await ac.get(f"/api/documents/{doc_id}/analysis", headers=headers)
        assert get_anal.status_code == 200
        assert get_anal.json()["total_entities"] == initial_count + 1

        # 5. Execute Permanent Redaction
        all_ents = get_anal.json()["entities"]
        selections = [{"entity_id": e["id"], "action": "REDACT"} for e in all_ents]

        redact_res = await ac.post(f"/api/documents/{doc_id}/redact", headers=headers, json={
            "redaction_style": "SOLID_BLACK",
            "selections": selections
        })
        assert redact_res.status_code == 200

        # 6. Run Forensic Post-Redaction Verification
        verify_res = await ac.post(f"/api/documents/{doc_id}/verify", headers=headers)
        assert verify_res.status_code == 200
        verif_data = verify_res.json()
        assert verif_data["passed"] is True
        assert verif_data["remaining_leaks_count"] == 0

        # Check GET verification
        get_verif = await ac.get(f"/api/documents/{doc_id}/verification", headers=headers)
        assert get_verif.status_code == 200
        assert get_verif.json()["passed"] is True

        # 7. Check Dashboard Activity & Risk Distribution
        dash_act = await ac.get("/api/dashboard/activity", headers=headers)
        assert dash_act.status_code == 200
        assert len(dash_act.json()) > 0

        dash_dist = await ac.get("/api/dashboard/risk-distribution", headers=headers)
        assert dash_dist.status_code == 200
        assert "LOW" in dash_dist.json()
        assert "CRITICAL" in dash_dist.json()

        # 8. Clean up document
        del_res = await ac.delete(f"/api/documents/{doc_id}", headers=headers)
        assert del_res.status_code == 200
