from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import get_password_hash
from app.models.centre import AkshayaCentre
from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile
from app.models.service import (
    CentreSupportedService,
    Service,
    ServiceDocumentRequirement,
    ServiceRequirementAllowedFileType,
)
from app.models.user import User


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _setup_family_vault_scenario(db: Session, tmp_path: Path) -> dict:
    pw_hash = get_password_hash("Pass123!")

    centre = AkshayaCentre(
        id=uuid4(),
        name="Vault Test Centre",
        code=f"VTC-{uuid4().hex[:6]}",
        address_text="Test Addr",
        district="Ernakulam",
        is_active=True,
    )
    db.add(centre)
    db.flush()

    cit1 = User(
        id=uuid4(),
        email=f"cit1_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="citizen",
        is_active=True,
    )
    cit2 = User(
        id=uuid4(),
        email=f"cit2_{uuid4().hex[:6]}@example.com",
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
    cadmin = User(
        id=uuid4(),
        email=f"cadmin_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_administrator",
        is_active=True,
    )
    sysadmin = User(
        id=uuid4(),
        email=f"sysadmin_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="system_administrator",
        is_active=True,
    )
    db.add_all([cit1, cit2, emp, cadmin, sysadmin])
    db.flush()

    db.add(CitizenProfile(user_id=cit1.id, full_name="Citizen One"))
    db.add(CitizenProfile(user_id=cit2.id, full_name="Citizen Two"))
    db.add(
        EmployeeProfile(
            user_id=emp.id,
            centre_id=centre.id,
            full_name="Employee One",
            approval_status="APPROVED",
            is_available=True,
            max_active_requests=10,
        )
    )
    db.add(CentreAdministrator(user_id=cadmin.id, centre_id=centre.id, full_name="Centre Admin"))

    service = Service(
        id=uuid4(),
        code=f"SRV-{uuid4().hex[:6]}",
        name="Income Certificate",
        service_type="A",
        base_fee=50,
        is_active=True,
    )
    db.add(service)
    db.flush()

    db.add(CentreSupportedService(centre_id=centre.id, service_id=service.id, is_active=True))
    req_doc = ServiceDocumentRequirement(
        id=uuid4(),
        service_id=service.id,
        name="ID Proof",
        requirement_type="REQUIRED",
        is_reusable=True,
        is_active=True,
    )
    db.add(req_doc)
    db.flush()
    db.add(
        ServiceRequirementAllowedFileType(
            requirement_id=req_doc.id,
            mime_type="application/pdf",
        )
    )
    db.commit()

    return {
        "centre": centre,
        "service": service,
        "req_doc": req_doc,
        "cit1_email": cit1.email,
        "cit2_email": cit2.email,
        "emp_email": emp.email,
        "cadmin_email": cadmin.email,
        "sysadmin_email": sysadmin.email,
    }


def test_family_snapshot_vault_copy_isolation_and_permissions(
    client: TestClient,
    db_session: Session,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings()
    monkeypatch.setattr(settings, "file_storage_path", str(tmp_path))

    ctx = _setup_family_vault_scenario(db_session, tmp_path)
    cit1_headers = _login(client, ctx["cit1_email"], "Pass123!")
    cit2_headers = _login(client, ctx["cit2_email"], "Pass123!")
    emp_headers = _login(client, ctx["emp_email"], "Pass123!")
    cadmin_headers = _login(client, ctx["cadmin_email"], "Pass123!")
    sysadmin_headers = _login(client, ctx["sysadmin_email"], "Pass123!")

    # Staff & admins are strictly denied access to family-members and vault
    for headers in (emp_headers, cadmin_headers, sysadmin_headers):
        assert client.get("/api/v1/family-members/", headers=headers).status_code == 403
        assert client.get("/api/v1/vault/documents", headers=headers).status_code == 403

    # Citizen 1 adds a family member
    r_fm = client.post(
        "/api/v1/family-members/",
        headers=cit1_headers,
        json={
            "full_name": "Asha Nair",
            "relationship": "SPOUSE",
            "date_of_birth": "1992-05-14",
            "id_number_masked": "XXXX-1234",
        },
    )
    assert r_fm.status_code == 201, r_fm.text
    fm_id = r_fm.json()["id"]

    # Citizen 2 cannot edit or delete Citizen 1's family member
    assert (
        client.patch(
            f"/api/v1/family-members/{fm_id}",
            headers=cit2_headers,
            json={"full_name": "Hacked"},
        ).status_code
        == 403
    )
    assert client.delete(f"/api/v1/family-members/{fm_id}", headers=cit2_headers).status_code == 403

    # Citizen 1 creates a request for Asha Nair -> snapshot saved
    r_req = client.post(
        "/api/v1/requests/",
        headers=cit1_headers,
        json={"service_id": str(ctx["service"].id), "family_member_id": fm_id},
    )
    assert r_req.status_code == 201, r_req.text
    req_id = r_req.json()["id"]
    assert r_req.json()["applicant_snapshot"]["full_name"] == "Asha Nair"
    assert r_req.json()["applicant_snapshot"]["relationship"] == "SPOUSE"

    # Deleting the family member does NOT alter the request's snapshot
    assert client.delete(f"/api/v1/family-members/{fm_id}", headers=cit1_headers).status_code == 204
    req_after = client.get(f"/api/v1/requests/{req_id}", headers=cit1_headers)
    assert req_after.status_code == 200
    assert req_after.json()["applicant_snapshot"]["full_name"] == "Asha Nair"

    # Citizen 1 uploads a PDF to private vault
    pdf_bytes = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF\n"
    r_up = client.post(
        "/api/v1/vault/documents",
        headers=cit1_headers,
        data={"document_type": "Aadhaar", "expiry_date": "2030-12-31"},
        files={"file": ("aadhaar.pdf", pdf_bytes, "application/pdf")},
    )
    assert r_up.status_code == 201, r_up.text
    vault_doc_id = r_up.json()["id"]

    # Citizen 2 cannot download or delete Citizen 1's vault doc
    assert (
        client.get(f"/api/v1/vault/documents/{vault_doc_id}/download", headers=cit2_headers).status_code
        == 403
    )
    assert (
        client.delete(f"/api/v1/vault/documents/{vault_doc_id}", headers=cit2_headers).status_code
        == 403
    )

    # Citizen 1 attaches vault doc to request (copies file)
    r_attach = client.post(
        f"/api/v1/requests/{req_id}/documents/attach-from-vault",
        headers=cit1_headers,
        json={"requirement_id": str(ctx["req_doc"].id), "vault_document_id": vault_doc_id},
    )
    assert r_attach.status_code == 201, r_attach.text
    req_doc_id = r_attach.json()["id"]

    # Citizen 1 deletes the vault doc -> request's copied file still downloads cleanly
    assert client.delete(f"/api/v1/vault/documents/{vault_doc_id}", headers=cit1_headers).status_code == 204
    r_dl = client.get(f"/api/v1/requests/{req_id}/documents/{req_doc_id}/download", headers=cit1_headers)
    assert r_dl.status_code == 200
    assert r_dl.content == pdf_bytes


def test_vault_storage_quota_enforcement(
    client: TestClient,
    db_session: Session,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings()
    monkeypatch.setattr(settings, "file_storage_path", str(tmp_path))
    monkeypatch.setattr(settings, "vault_quota_bytes", 100)

    ctx = _setup_family_vault_scenario(db_session, tmp_path)
    cit1_headers = _login(client, ctx["cit1_email"], "Pass123!")

    oversized_pdf = b"%PDF-1.4\n" + (b"0" * 150)
    r_up = client.post(
        "/api/v1/vault/documents",
        headers=cit1_headers,
        data={"document_type": "Income Certificate"},
        files={"file": ("big.pdf", oversized_pdf, "application/pdf")},
    )
    assert r_up.status_code == 413
    assert "quota" in r_up.json()["detail"].lower()
