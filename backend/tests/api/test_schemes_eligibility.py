from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.centre import AkshayaCentre
from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile
from app.models.service import Service
from app.models.user import User


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_schemes_and_eligibility_checker(client: TestClient, db_session: Session) -> None:
    pw_hash = get_password_hash("Pass123!")

    centre = AkshayaCentre(
        id=uuid4(),
        name="Scheme Test Centre",
        code=f"STC-{uuid4().hex[:6]}",
        address_text="Addr",
        district="Ernakulam",
        is_active=True,
    )
    db_session.add(centre)
    db_session.flush()

    cit = User(
        id=uuid4(),
        email=f"cit_{uuid4().hex[:6]}@example.com",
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
        email=f"sys_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="system_administrator",
        is_active=True,
    )
    db_session.add_all([cit, emp, cadmin, sysadmin])
    db_session.flush()

    db_session.add(CitizenProfile(user_id=cit.id, full_name="Cit"))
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
    db_session.add(CentreAdministrator(user_id=cadmin.id, centre_id=centre.id, full_name="CAdmin"))

    service = Service(
        id=uuid4(),
        code=f"SRV-{uuid4().hex[:6]}",
        name="Welfare Pension",
        service_type="A",
        base_fee=0,
        is_active=True,
    )
    db_session.add(service)
    db_session.commit()

    cit_headers = _login(client, cit.email, "Pass123!")
    emp_headers = _login(client, emp.email, "Pass123!")
    cadmin_headers = _login(client, cadmin.email, "Pass123!")
    sys_headers = _login(client, sysadmin.email, "Pass123!")

    # Non-sysadmin roles denied on admin scheme & rule endpoints
    for h in (cit_headers, emp_headers, cadmin_headers):
        assert client.get("/api/v1/admin/schemes", headers=h).status_code == 403
        assert client.get("/api/v1/admin/eligibility-rules", headers=h).status_code == 403

    # Sysadmin creates a real scheme and a demo scheme
    r_real = client.post(
        "/api/v1/admin/schemes",
        headers=sys_headers,
        json={
            "title_en": "Kerala Senior Pension",
            "description_en": "Monthly pension for senior citizens",
            "department": "Social Justice",
            "category": "Welfare",
            "official_source_url": "https://sjd.kerala.gov.in",
            "last_verified_at": "2026-12-01",
            "is_demo": False,
        },
    )
    assert r_real.status_code == 201, r_real.text
    scheme_id = r_real.json()["id"]

    r_demo = client.post(
        "/api/v1/admin/schemes",
        headers=sys_headers,
        json={
            "title_en": "Demo Housing Grant",
            "description_en": "Demo only",
            "department": "Housing",
            "category": "Housing",
            "official_source_url": "https://example.gov.in",
            "last_verified_at": "2026-12-01",
            "is_demo": True,
        },
    )
    assert r_demo.status_code == 201

    # Default directory hides demo schemes
    dir_default = client.get("/api/v1/schemes/").json()
    assert any(s["id"] == scheme_id for s in dir_default)
    assert all(not s["is_demo"] for s in dir_default)

    # include_demo=true shows demo schemes
    dir_demo = client.get("/api/v1/schemes/", params={"include_demo": True}).json()
    assert any(s["is_demo"] for s in dir_demo)

    # Search & category filter
    dir_filtered = client.get("/api/v1/schemes/", params={"q": "Senior", "category": "Welfare"}).json()
    assert len(dir_filtered) == 1

    # Sysadmin adds eligibility rules for scheme
    assert (
        client.post(
            "/api/v1/admin/eligibility-rules",
            headers=sys_headers,
            json={
                "scheme_id": scheme_id,
                "question_key": "annual_income",
                "question_text_en": "Annual family income (INR)",
                "answer_type": "NUMBER",
                "rule_operator": "LTE",
                "expected_value": "100000",
                "is_required": True,
            },
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/v1/admin/eligibility-rules",
            headers=sys_headers,
            json={
                "scheme_id": scheme_id,
                "question_key": "is_kerala_resident",
                "question_text_en": "Are you a resident of Kerala?",
                "answer_type": "BOOLEAN",
                "rule_operator": "EQ",
                "expected_value": "true",
                "is_required": True,
            },
        ).status_code
        == 201
    )

    # Check: likely_eligible
    r_ok = client.post(
        "/api/v1/eligibility/check",
        json={
            "scheme_id": scheme_id,
            "answers": {"annual_income": 80000, "is_kerala_resident": True},
        },
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["status"] == "likely_eligible"
    assert r_ok.json()["guidance_only"] is True

    # Check: likely_not_eligible
    r_no = client.post(
        "/api/v1/eligibility/check",
        json={
            "scheme_id": scheme_id,
            "answers": {"annual_income": 250000, "is_kerala_resident": True},
        },
    )
    assert r_no.status_code == 200
    assert r_no.json()["status"] == "likely_not_eligible"

    # Check: cannot_tell (missing required answer)
    r_unsure = client.post(
        "/api/v1/eligibility/check",
        json={"scheme_id": scheme_id, "answers": {"annual_income": 50000}},
    )
    assert r_unsure.status_code == 200
    assert r_unsure.json()["status"] == "cannot_tell"

    # Guidance only: service with failing rule still allows creating a service request
    assert (
        client.post(
            "/api/v1/admin/eligibility-rules",
            headers=sys_headers,
            json={
                "service_id": str(service.id),
                "question_key": "age",
                "question_text_en": "Age >= 60",
                "answer_type": "NUMBER",
                "rule_operator": "GTE",
                "expected_value": "60",
            },
        ).status_code
        == 201
    )
    r_srv_check = client.post(
        "/api/v1/eligibility/check",
        json={"service_id": str(service.id), "answers": {"age": 30}},
    )
    assert r_srv_check.json()["status"] == "likely_not_eligible"
    assert (
        client.post(
            "/api/v1/requests/",
            headers=cit_headers,
            json={"service_id": str(service.id)},
        ).status_code
        == 201
    )
