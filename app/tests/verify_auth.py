from datetime import timedelta
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import create_access_token

client = TestClient(app)


def run_verification():
    # 1. Mint tokens for all 3 roles
    tokens = {}
    for role in ("employee", "manager", "admin"):
        r = client.post("/auth/token", json={"user_id": f"user_{role}", "role": role})
        assert r.status_code == 200, f"Token issuance failed for {role}: {r.text}"
        tokens[role] = r.json()["access_token"]

    # 2. GET /whoami -> 200 OK for every valid role
    for role, token in tokens.items():
        r = client.get("/whoami", headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200, f"/whoami failed for {role}: {r.status_code}"
        assert r.json() == {"user_id": f"user_{role}", "role": role}
        assert "X-Request-ID" in r.headers
    print("[PASS] GET /whoami returns 200 OK with user_id & role for all valid tokens")

    # 3. GET /whoami -> 401 Unauthorized for missing, invalid, and expired tokens
    assert client.get("/whoami").status_code == 401
    assert client.get("/whoami", headers={"Authorization": "Bearer invalid.jwt"}).status_code == 401
    expired = create_access_token("user_admin", "admin", expires_delta=timedelta(seconds=-10))
    assert client.get("/whoami", headers={"Authorization": f"Bearer {expired}"}).status_code == 401
    print("[PASS] GET /whoami returns 401 Unauthorized on missing/invalid/expired tokens")

    # 4. GET /admin/ping -> 403 Forbidden for employee and manager
    for forbidden_role in ("employee", "manager"):
        r = client.get("/admin/ping", headers={"Authorization": f"Bearer {tokens[forbidden_role]}"})
        assert r.status_code == 403, f"Expected 403 for {forbidden_role}, got {r.status_code}"
    print("[PASS] GET /admin/ping returns 403 Forbidden for employee and manager")

    # 5. GET /admin/ping -> 200 OK for admin
    r = client.get("/admin/ping", headers={"Authorization": f"Bearer {tokens['admin']}"})
    assert r.status_code == 200, f"Expected 200 for admin, got {r.status_code}"
    print("[PASS] GET /admin/ping returns 200 OK for admin")

    print("\nAll auth & RBAC checks passed!")


if __name__ == "__main__":
    run_verification()
