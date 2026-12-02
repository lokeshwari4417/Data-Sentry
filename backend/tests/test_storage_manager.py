import pytest
import io
import fitz
import hashlib
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.database import init_db
from app.services.cleanup_service import CleanupService, calculate_sha256

@pytest.mark.asyncio
async def test_storage_manager_lifecycle():
    await init_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # 1. Create a synthetic test PDF with fixed bytes
        pdf_bytes_io = io.BytesIO()
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 72), "CONFIDENTIAL INVOICE: PAN ABCDE1234F Amount 50000 INR.")
        doc.save(pdf_bytes_io)
        doc.close()
        fixed_pdf_bytes = pdf_bytes_io.getvalue()
        expected_sha256 = hashlib.sha256(fixed_pdf_bytes).hexdigest()

        # 2. Upload original document
        files_1 = {"file": ("vendor_invoice_original.pdf", fixed_pdf_bytes, "application/pdf")}
        res_1 = await ac.post("/api/documents/upload", files=files_1)
        assert res_1.status_code == 201
        doc1_id = res_1.json()["id"]

        # 3. Upload EXACT SAME bytes with a different filename (duplicate!)
        files_2 = {"file": ("vendor_invoice_copy_2.pdf", fixed_pdf_bytes, "application/pdf")}
        res_2 = await ac.post("/api/documents/upload", files=files_2)
        assert res_2.status_code == 201
        doc2_id = res_2.json()["id"]

        # 4. Upload a synthetic benchmark dummy document
        dummy_io = io.BytesIO()
        doc_dummy = fitz.open()
        p = doc_dummy.new_page()
        p.insert_text((50, 72), "CONFIDENTIAL PERSONAL DATA RECORD Rajesh Sharma Aadhaar 2345 6789 0123")
        doc_dummy.save(dummy_io)
        doc_dummy.close()
        dummy_bytes = dummy_io.getvalue()

        files_3 = {"file": ("Rajesh_Sharma_Confidential.pdf", dummy_bytes, "application/pdf")}
        res_3 = await ac.post("/api/documents/upload", files=files_3)
        assert res_3.status_code == 201
        doc3_id = res_3.json()["id"]

        # 5. Call GET /api/storage/scan
        scan_res = await ac.get("/api/storage/scan")
        assert scan_res.status_code == 200
        scan_data = scan_res.json()

        assert scan_data["total_documents"] >= 3
        assert scan_data["total_storage_bytes"] > 0

        # Find items
        items_by_id = {item["id"]: item for item in scan_data["items"]}
        
        # Check original
        assert doc1_id in items_by_id
        item1 = items_by_id[doc1_id]
        assert item1["sha256"] == expected_sha256
        assert item1["is_original"] == True

        # Check duplicate
        assert doc2_id in items_by_id
        item2 = items_by_id[doc2_id]
        assert item2["sha256"] == expected_sha256
        assert item2["category"] == "DUPLICATE"
        assert item2["is_safe_to_delete"] == True
        assert item2["is_duplicate"] == True
        assert item2["duplicate_of_id"] == doc1_id

        # Check dummy sample
        assert doc3_id in items_by_id
        item3 = items_by_id[doc3_id]
        assert item3["category"] == "DUMMY_SAMPLE"
        assert item3["is_safe_to_delete"] == True

        # 6. Execute safe cleanup removing the duplicate (doc2_id) and dummy (doc3_id)
        cleanup_res = await ac.post("/api/storage/cleanup", json={
            "document_ids": [doc2_id, doc3_id],
            "clear_temporary": True,
            "remove_orphaned": True
        })
        assert cleanup_res.status_code == 200
        cleanup_data = cleanup_res.json()
        assert cleanup_data["success"] == True
        assert cleanup_data["duplicates_removed"] >= 1
        assert cleanup_data["storage_recovered_bytes"] > 0

        # 7. Verify doc1 (original) STILL EXISTS in DB and can be queried
        doc1_check = await ac.get(f"/api/documents/{doc1_id}")
        assert doc1_check.status_code == 200
        assert doc1_check.json()["id"] == doc1_id

        # 8. Verify doc2 (duplicate) is GONE (404)
        doc2_check = await ac.get(f"/api/documents/{doc2_id}")
        assert doc2_check.status_code == 404

        # 9. Verify doc3 (dummy) is GONE (404)
        doc3_check = await ac.get(f"/api/documents/{doc3_id}")
        assert doc3_check.status_code == 404

        # 10. Verify audit log contains STORAGE_CLEANUP
        audit_res = await ac.get("/api/audit")
        assert audit_res.status_code == 200
        logs = audit_res.json()
        cleanup_logs = [log for log in logs if log.get("action") == "STORAGE_CLEANUP"]
        assert len(cleanup_logs) >= 1
