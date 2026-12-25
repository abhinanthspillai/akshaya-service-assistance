from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.centre import AkshayaCentre
from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile
from app.models.request import ServiceRequest
from app.models.service import Service
from app.models.user import User


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_centre_and_platform_analytics_permissions_and_counts(
    client: TestClient, db_session: Session
) -> None:
    pw_hash = get_password_hash("Pass123!")

    centre_a = AkshayaCentre(
        id=uuid4(),
        name="Alpha Centre",
        code=f"ALP-{uuid4().hex[:6]}",
        address_text="Addr A",
        district="Ernakulam",
        is_active=True,
    )
    centre_b = AkshayaCentre(
        id=uuid4(),
        name="Beta Centre",
        code=f"BET-{uuid4().hex[:6]}",
        address_text="Addr B",
        district="Kottayam",
        is_active=True,
    )
    db_session.add_all([centre_a, centre_b])
    db_session.flush()

    cadmin_a = User(
        id=uuid4(),
        email=f"cadmin_a_{uuid4().hex[:6]}@example.com",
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
    citizen = User(
        id=uuid4(),
        email=f"cit_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="citizen",
        is_active=True,
    )
    emp_a = User(
        id=uuid4(),
        email=f"emp_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_employee",
        is_active=True,
    )
    db_session.add_all([cadmin_a, sysadmin, citizen, emp_a])
    db_session.flush()

    db_session.add(
        CentreAdministrator(user_id=cadmin_a.id, centre_id=centre_a.id, full_name="Admin A")
    )
    db_session.add(
        EmployeeProfile(
            user_id=emp_a.id,
            centre_id=centre_a.id,
            full_name="Emp A",
            approval_status="APPROVED",
            is_available=True,
            max_active_requests=10,
        )
    )
    db_session.add(CitizenProfile(user_id=citizen.id, full_name="Cit"))

    service = Service(
        id=uuid4(),
        code=f"SRV-{uuid4().hex[:6]}",
        name="Income Certificate",
        service_type="A",
        is_active=True,
        base_fee=50,
    )
    db_session.add(service)
    db_session.flush()

    db_session.add_all(
        [
            ServiceRequest(
                id=uuid4(),
                citizen_id=citizen.id,
                service_id=service.id,
                selected_centre_id=centre_a.id,
                status="WAITING_FOR_CENTRE",
                service_type_snapshot="A",
                service_name_snapshot="Income Certificate",
            ),
            ServiceRequest(
                id=uuid4(),
                citizen_id=citizen.id,
                service_id=service.id,
                selected_centre_id=centre_a.id,
                status="COMPLETED",
                service_type_snapshot="A",
                service_name_snapshot="Income Certificate",
            ),
            ServiceRequest(
                id=uuid4(),
                citizen_id=citizen.id,
                service_id=service.id,
                selected_centre_id=centre_b.id,
                status="CANCELLED",
                service_type_snapshot="A",
                service_name_snapshot="Income Certificate",
            ),
        ]
    )
    db_session.commit()

    cadmin_headers = _login(client, cadmin_a.email, "Pass123!")
    sysadmin_headers = _login(client, sysadmin.email, "Pass123!")
    cit_headers = _login(client, citizen.email, "Pass123!")
    emp_headers = _login(client, emp_a.email, "Pass123!")

    # Citizen and centre_employee cannot access analytics
    assert client.get("/api/v1/analytics/centre", headers=cit_headers).status_code == 403
    assert client.get("/api/v1/analytics/platform", headers=cit_headers).status_code == 403
    assert client.get("/api/v1/analytics/centre", headers=emp_headers).status_code == 403
    assert client.get("/api/v1/analytics/platform", headers=emp_headers).status_code == 403

    # Centre admin cannot access platform analytics or another centre
    assert client.get("/api/v1/analytics/platform", headers=cadmin_headers).status_code == 403
    assert (
        client.get(
            "/api/v1/analytics/centre",
            headers=cadmin_headers,
            params={"centre_id": str(centre_b.id)},
        ).status_code
        == 403
    )

    # Centre admin gets own centre analytics
    r_centre = client.get("/api/v1/analytics/centre", headers=cadmin_headers)
    assert r_centre.status_code == 200, r_centre.text
    data_c = r_centre.json()
    assert data_c["centre_id"] == str(centre_a.id)
    assert data_c["total_requests"] == 2
    assert data_c["active_requests"] == 1
    assert data_c["completed_requests"] == 1

    # System admin gets platform analytics
    r_plat = client.get("/api/v1/analytics/platform", headers=sysadmin_headers)
    assert r_plat.status_code == 200, r_plat.text
    data_p = r_plat.json()
    assert data_p["total_centres"] == 2
    assert data_p["total_requests"] == 3
    assert len(data_p["top_services"]) == 1
    assert data_p["top_services"][0]["request_count"] == 3

