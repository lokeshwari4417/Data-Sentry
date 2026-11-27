import pytest
import io
import fitz
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.database import init_db

@pytest.mark.asyncio
async def test_full_api_workflow_end_to_end():
    await init_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # 1. Health check
        res = await ac.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "HEALTHY"

        # 2. Register user
        user_email = "analyst.test@datasentry.com"
        user_pass = "SecurePass123!@"
        reg_res = await ac.post("/api/auth/register", json={
            "email": user_email,
            "password": user_pass,
            "full_name": "Test Security Officer"
        })
        assert reg_res.status_code in [201, 400] # 201 created or already exists from previous run

        # 3. Login
        login_res = await ac.post("/api/auth/login", json={
            "email": user_email,
            "password": user_pass
        })
        assert login_res.status_code == 200
        token_data = login_res.json()
        token = token_data["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 4. User profile check
        me_res = await ac.get("/api/auth/me", headers=headers)
        assert me_res.status_code == 200
        assert me_res.json()["email"] == user_email

        # 5. Create synthetic PDF with sensitive data in memory and upload
        pdf_bytes_io = io.BytesIO()
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 72), "Official Statement: PAN number ABCDE1234F and UPI payment to test@okhdfcbank.")
        doc.save(pdf_bytes_io)
        doc.close()
        pdf_bytes = pdf_bytes_io.getvalue()

        files = {"file": ("statement.pdf", pdf_bytes, "application/pdf")}
        upload_res = await ac.post("/api/documents/upload", headers=headers, files=files)
        assert upload_res.status_code == 201
        doc_id = upload_res.json()["id"]

        # 6. Analyze document
        analyze_res = await ac.post(f"/api/documents/{doc_id}/analyze", headers=headers)
        assert analyze_res.status_code == 200
        analysis_data = analyze_res.json()
        assert analysis_data["total_entities"] >= 2
        assert analysis_data["risk_score"] > 0

        # 7. Redact document
        entities = analysis_data["entities"]
        selections = [{"entity_id": ent["id"], "action": "REDACT"} for ent in entities]

        redact_res = await ac.post(
            f"/api/documents/{doc_id}/redact",
            headers=headers,
            json={
                "redaction_style": "SOLID_BLACK",
                "selections": selections
            }
        )
        assert redact_res.status_code == 200
        assert redact_res.json()["status"] == "completed"

        # 8. Verification outcome
        verif_res = await ac.get(f"/api/documents/{doc_id}/verification", headers=headers)
        assert verif_res.status_code == 200
        assert verif_res.json()["passed"] == True
        assert verif_res.json()["remaining_leaks_count"] == 0

        # 9. Download protected document
        download_res = await ac.get(f"/api/documents/{doc_id}/download", headers=headers)
        assert download_res.status_code == 200
        assert len(download_res.content) > 100

        # 10. Dashboard overview
        dash_res = await ac.get("/api/dashboard/overview", headers=headers)
        assert dash_res.status_code == 200
        dash_data = dash_res.json()
        assert dash_data["total_documents"] >= 1
        assert dash_data["documents_protected"] >= 1
