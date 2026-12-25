from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.orm import Session

from app.api.endpoints.public import reset_public_rate_limiter
from app.core.config import get_settings
from app.core.security import get_password_hash
from app.models.centre import AkshayaCentre
from app.models.profile import CitizenProfile, EmployeeProfile
from app.models.service import CentreSupportedService, Service
from app.models.user import User


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_public_tracking_no_pii_rate_limit_and_certificate_verification(
    client: TestClient,
    db_session: Session,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reset_public_rate_limiter()
    settings = get_settings()
    monkeypatch.setattr(settings, "file_storage_path", str(tmp_path))

    pw_hash = get_password_hash("Pass123!")
    centre = AkshayaCentre(
        id=uuid4(),
        name="Secret Centre Name",
        code=f"SCN-{uuid4().hex[:6]}",
        address_text="Secret Addr",
        district="Ernakulam",
        is_active=True,
    )
    db_session.add(centre)
    db_session.flush()

    cit = User(
        id=uuid4(),
        email=f"secret_cit_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="citizen",
        is_active=True,
    )
    emp = User(
        id=uuid4(),
        email=f"emp_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_employee",
        is_active=True,
    )
    db_session.add_all([cit, emp])
    db_session.flush()

    db_session.add(CitizenProfile(user_id=cit.id, full_name="Confidential Citizen Name", phone="9999988888"))
    db_session.add(
        EmployeeProfile(
            user_id=emp.id,
            centre_id=centre.id,
            full_name="Emp",
            approval_status="APPROVED",
            is_available=True,
            max_active_requests=10,
        )
    )

    service = Service(
        id=uuid4(),
        code=f"SRV-{uuid4().hex[:6]}",
        name="Nativity Certificate",
        service_type="A",
        base_fee=0,
        is_active=True,
    )
    db_session.add(service)
    db_session.flush()
    db_session.add(CentreSupportedService(centre_id=centre.id, service_id=service.id, is_active=True))
    db_session.commit()

    cit_headers = _login(client, cit.email, "Pass123!")
    emp_headers = _login(client, emp.email, "Pass123!")

    # Create & complete request
    r_req = client.post(
        "/api/v1/requests/",
        headers=cit_headers,
        json={"service_id": str(service.id)},
    )
    assert r_req.status_code == 201
    req_id = r_req.json()["id"]
    tracking_code = r_req.json()["tracking_code"]
    assert tracking_code and tracking_code.startswith("SHY-")

    assert (
        client.post(
            f"/api/v1/requests/{req_id}/select-centre",
            headers=cit_headers,
            json={"centre_id": str(centre.id)},
        ).status_code
        == 200
    )
    assert client.post(f"/api/v1/requests/{req_id}/submit", headers=cit_headers).status_code == 200
    assert client.post(f"/api/v1/requests/{req_id}/accept", headers=emp_headers).status_code == 200
    assert client.post(f"/api/v1/requests/{req_id}/start-review", headers=emp_headers).status_code == 200
    assert client.post(f"/api/v1/requests/{req_id}/mark-ready", headers=emp_headers).status_code == 200
    assert client.post(f"/api/v1/requests/{req_id}/start-processing", headers=emp_headers).status_code == 200
    assert (
        client.post(
            f"/api/v1/requests/{req_id}/complete",
            headers=emp_headers,
            json={"remarks": "Issued"},
        ).status_code
        == 200
    )

    # Public tracking without auth: returns service & status only, NO PII
    r_track = client.get(f"/api/v1/public/track/{tracking_code}")
    assert r_track.status_code == 200, r_track.text
    track_data = r_track.json()
    assert track_data["service_name"] == "Nativity Certificate"
    assert track_data["status"] == "COMPLETED"
    raw_text = r_track.text
    assert "Confidential Citizen Name" not in raw_text
    assert "9999988888" not in raw_text
    assert "Secret Centre Name" not in raw_text
    assert "secret_cit" not in raw_text

    # Upload certificate -> creates verification record + SHA-256
    cert_bytes = b"%PDF-1.4\n%SAHAYA-CERTIFICATE\n%%EOF\n"
    expected_hash = sha256(cert_bytes).hexdigest()

    # Citizen cannot upload certificate
    assert (
        client.post(
            f"/api/v1/requests/{req_id}/output/certificate",
            headers=cit_headers,
            files={"file": ("cert.pdf", cert_bytes, "application/pdf")},
        ).status_code
        == 403
    )

    r_cert = client.post(
        f"/api/v1/requests/{req_id}/output/certificate",
        headers=emp_headers,
        files={"file": ("cert.pdf", cert_bytes, "application/pdf")},
    )
    assert r_cert.status_code == 200, r_cert.text
    v_code = r_cert.json()["verification_code"]
    assert v_code and v_code.startswith("VRF-")

    # Public verify endpoint
    r_ver = client.get(
        f"/api/v1/public/verify/{v_code}",
        params={"file_sha256": expected_hash},
    )
    assert r_ver.status_code == 200, r_ver.text
    ver_data = r_ver.json()
    assert ver_data["verified"] is True
    assert ver_data["hash_match"] is True
    assert "does not replace official government verification" in ver_data["disclaimer"]

    # Wrong hash returns hash_match=False
    r_ver_bad = client.get(
        f"/api/v1/public/verify/{v_code}",
        params={"file_sha256": "0" * 64},
    )
    assert r_ver_bad.status_code == 200
    assert r_ver_bad.json()["hash_match"] is False

    # QR SVG endpoint
    r_qr = client.get(f"/api/v1/public/verify/{v_code}/qr")
    assert r_qr.status_code == 200
    assert "image/svg+xml" in r_qr.headers["content-type"]
    assert "<svg" in r_qr.text

    # Rate limit check (exceeding 30 req/min returns 429)
    reset_public_rate_limiter()
    for _ in range(30):
        assert client.get(f"/api/v1/public/track/{tracking_code}").status_code == 200
    assert client.get(f"/api/v1/public/track/{tracking_code}").status_code == 429
    reset_public_rate_limiter()
