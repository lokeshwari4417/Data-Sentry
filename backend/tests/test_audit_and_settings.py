import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.database import init_db

@pytest.mark.asyncio
async def test_auth_settings_and_account_deletion_lifecycle():
    await init_db()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        email = "auditor.lifecycle@datasentry.com"
        password = "AuditorSecurePass123!"

        # 1. Register
        reg_res = await ac.post("/api/auth/register", json={
            "email": email,
            "password": password,
            "full_name": "Audit Lifecycle User"
        })
        assert reg_res.status_code in [201, 400]

        # 2. Login
        login_res = await ac.post("/api/auth/login", json={
            "email": email,
            "password": password
        })
        assert login_res.status_code == 200
        token = login_res.json()["access_token"]
        refresh_token = login_res.json()["refresh_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Refresh token
        refresh_res = await ac.post("/api/auth/refresh", json={"refresh_token": refresh_token})
        assert refresh_res.status_code == 200
        new_token = refresh_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {new_token}"}

        # 4. Change password
        new_password = "NewAuditorPass456!"
        change_res = await ac.post("/api/auth/change-password", headers=headers, json={
            "current_password": password,
            "new_password": new_password
        })
        assert change_res.status_code == 200

        # Verify old password fails
        bad_login = await ac.post("/api/auth/login", json={"email": email, "password": password})
        assert bad_login.status_code == 401

        # Verify new password succeeds
        good_login = await ac.post("/api/auth/login", json={"email": email, "password": new_password})
        assert good_login.status_code == 200
        token = good_login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 5. Forgot password flow
        forgot_res = await ac.post("/api/auth/forgot-password", json={"email": email})
        assert forgot_res.status_code == 200
        reset_token = forgot_res.json().get("reset_token")
        assert reset_token is not None

        # Reset password
        reset_pass = "ResetPassword789!"
        reset_res = await ac.post("/api/auth/reset-password", json={
            "token": reset_token,
            "new_password": reset_pass
        })
        assert reset_res.status_code == 200

        # Login with reset password
        login_after_reset = await ac.post("/api/auth/login", json={"email": email, "password": reset_pass})
        assert login_after_reset.status_code == 200
        headers = {"Authorization": f"Bearer {login_after_reset.json()['access_token']}"}

        # 6. User Settings
        settings_get = await ac.get("/api/settings", headers=headers)
        assert settings_get.status_code == 200
        cur_settings = settings_get.json()
        assert "theme" in cur_settings

        # Update settings
        settings_put = await ac.put("/api/settings", headers=headers, json={
            "theme": "light",
            "default_redaction_style": "TEXT_REDACTED",
            "auto_verify": True
        })
        assert settings_put.status_code == 200
        updated = settings_put.json()
        assert updated["theme"] == "light"
        assert updated["default_redaction_style"] == "TEXT_REDACTED"
        assert updated["auto_verify"] is True

        # 7. Audit logs
        audit_res = await ac.get("/api/audit/logs", headers=headers)
        assert audit_res.status_code == 200
        logs = audit_res.json()
        assert isinstance(logs, list)
        assert len(logs) > 0

        # 8. Delete Account
        delete_res = await ac.delete("/api/settings/account", headers=headers)
        assert delete_res.status_code == 200

        # Verify token is now invalid / user no longer exists
        after_del = await ac.get("/api/auth/me", headers=headers)
        assert after_del.status_code == 401
