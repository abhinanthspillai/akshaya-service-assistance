from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.centre import AkshayaCentre
from app.models.notification import Notification
from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile
from app.models.service import Service
from app.models.ticket import SupportTicket
from app.models.user import User


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _setup_actors(db_session: Session) -> dict:
    pw_hash = get_password_hash("Pass123!")

    centre_a = AkshayaCentre(
        id=uuid4(),
        name="Audit Centre A",
        code=f"AUA-{uuid4().hex[:6]}",
        address_text="Addr A",
        district="Ernakulam",
        is_active=True,
    )
    centre_b = AkshayaCentre(
        id=uuid4(),
        name="Audit Centre B",
        code=f"AUB-{uuid4().hex[:6]}",
        address_text="Addr B",
        district="Kottayam",
        is_active=True,
    )
    db_session.add_all([centre_a, centre_b])
    db_session.flush()

    sysadmin = User(
        id=uuid4(),
        email=f"audit_sys_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="system_administrator",
        is_active=True,
    )
    cadmin_a = User(
        id=uuid4(),
        email=f"audit_ca_a_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_administrator",
        is_active=True,
    )
    cadmin_b = User(
        id=uuid4(),
        email=f"audit_ca_b_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_administrator",
        is_active=True,
    )
    emp_a = User(
        id=uuid4(),
        email=f"audit_emp_a_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_employee",
        is_active=True,
    )
    emp_b = User(
        id=uuid4(),
        email=f"audit_emp_b_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_employee",
        is_active=True,
    )
    cit_1 = User(
        id=uuid4(),
        email=f"audit_cit_1_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="citizen",
        is_active=True,
    )
    cit_2 = User(
        id=uuid4(),
        email=f"audit_cit_2_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="citizen",
        is_active=True,
    )
    db_session.add_all([sysadmin, cadmin_a, cadmin_b, emp_a, emp_b, cit_1, cit_2])
    db_session.flush()

    db_session.add_all(
        [
            CentreAdministrator(user_id=cadmin_a.id, centre_id=centre_a.id, full_name="Admin A"),
            CentreAdministrator(user_id=cadmin_b.id, centre_id=centre_b.id, full_name="Admin B"),
            EmployeeProfile(user_id=emp_a.id, centre_id=centre_a.id, full_name="Emp A"),
            EmployeeProfile(user_id=emp_b.id, centre_id=centre_b.id, full_name="Emp B"),
            CitizenProfile(user_id=cit_1.id, full_name="Citizen 1"),
            CitizenProfile(user_id=cit_2.id, full_name="Citizen 2"),
        ]
    )

    service = Service(
        id=uuid4(),
        name="Audit Service",
        code=f"AUD-{uuid4().hex[:6]}",
        description="Desc",
        service_type="A",
        base_fee=100,
        retention_days=30,
        is_active=True,
    )
    db_session.add(service)
    db_session.commit()

    return {
        "centre_a": centre_a,
        "centre_b": centre_b,
        "sysadmin": sysadmin,
        "cadmin_a": cadmin_a,
        "cadmin_b": cadmin_b,
        "emp_a": emp_a,
        "emp_b": emp_b,
        "cit_1": cit_1,
        "cit_2": cit_2,
        "service": service,
    }


def test_visit_slots_and_slot_settings_permissions(client: TestClient, db_session: Session) -> None:
    actors = _setup_actors(db_session)
    cid_a = str(actors["centre_a"].id)

    h_cit = _login(client, actors["cit_1"].email, "Pass123!")
    h_emp_a = _login(client, actors["emp_a"].email, "Pass123!")
    h_emp_b = _login(client, actors["emp_b"].email, "Pass123!")
    h_ca_a = _login(client, actors["cadmin_a"].email, "Pass123!")
    h_ca_b = _login(client, actors["cadmin_b"].email, "Pass123!")
    h_sys = _login(client, actors["sysadmin"].email, "Pass123!")

    # GET /centres/{centre_id}/visit-slots: citizen and other-centre staff/admins denied
    assert client.get(f"/api/v1/centres/{cid_a}/visit-slots", headers=h_cit).status_code == 403
    assert client.get(f"/api/v1/centres/{cid_a}/visit-slots", headers=h_emp_b).status_code == 403
    assert client.get(f"/api/v1/centres/{cid_a}/visit-slots", headers=h_ca_b).status_code == 403
    assert client.get(f"/api/v1/centres/{cid_a}/visit-slots", headers=h_emp_a).status_code == 200
    assert client.get(f"/api/v1/centres/{cid_a}/visit-slots", headers=h_ca_a).status_code == 200
    assert client.get(f"/api/v1/centres/{cid_a}/visit-slots", headers=h_sys).status_code == 200

    # PUT /centres/{centre_id}/slot-settings: citizen, employee, other-centre admin denied
    payload = {
        "working_days": [0, 1, 2, 3, 4],
        "start_time": "09:00:00",
        "end_time": "17:00:00",
        "slot_length_minutes": 15,
    }
    assert client.put(f"/api/v1/centres/{cid_a}/slot-settings", json=payload, headers=h_cit).status_code == 403
    assert client.put(f"/api/v1/centres/{cid_a}/slot-settings", json=payload, headers=h_emp_a).status_code == 403
    assert client.put(f"/api/v1/centres/{cid_a}/slot-settings", json=payload, headers=h_ca_b).status_code == 403
    assert client.put(f"/api/v1/centres/{cid_a}/slot-settings", json=payload, headers=h_ca_a).status_code == 200


def test_centres_services_employees_and_users_permissions(
    client: TestClient, db_session: Session
) -> None:
    actors = _setup_actors(db_session)
    cid_a = str(actors["centre_a"].id)
    sid = str(actors["service"].id)

    h_cit = _login(client, actors["cit_1"].email, "Pass123!")
    h_emp_a = _login(client, actors["emp_a"].email, "Pass123!")
    h_ca_a = _login(client, actors["cadmin_a"].email, "Pass123!")
    h_ca_b = _login(client, actors["cadmin_b"].email, "Pass123!")
    h_sys = _login(client, actors["sysadmin"].email, "Pass123!")

    # Centres create / patch
    new_centre = {
        "name": "New Centre",
        "code": f"NEW-{uuid4().hex[:6]}",
        "address_text": "123 St",
        "district": "Thrissur",
    }
    assert client.post("/api/v1/centres/", json=new_centre, headers=h_cit).status_code == 403
    assert client.post("/api/v1/centres/", json=new_centre, headers=h_emp_a).status_code == 403
    assert client.post("/api/v1/centres/", json=new_centre, headers=h_ca_a).status_code == 403
    assert client.patch(f"/api/v1/centres/{cid_a}", json={"name": "X"}, headers=h_cit).status_code == 403
    assert client.patch(f"/api/v1/centres/{cid_a}", json={"name": "X"}, headers=h_ca_b).status_code == 403

    # Centre services create / patch / delete
    cs_payload = {"service_id": sid, "centre_charge": 50, "is_available": True}
    assert client.post(f"/api/v1/centres/{cid_a}/services", json=cs_payload, headers=h_cit).status_code == 403
    assert client.post(f"/api/v1/centres/{cid_a}/services", json=cs_payload, headers=h_emp_a).status_code == 403
    assert client.post(f"/api/v1/centres/{cid_a}/services", json=cs_payload, headers=h_ca_b).status_code == 403
    assert client.patch(f"/api/v1/centres/{cid_a}/services/{sid}", json={"centre_charge": 60}, headers=h_ca_b).status_code == 403
    assert client.delete(f"/api/v1/centres/{cid_a}/services/{sid}", headers=h_ca_b).status_code == 403

    # Employees management
    assert client.get(f"/api/v1/centres/{cid_a}/employees", headers=h_cit).status_code == 403
    assert client.get(f"/api/v1/centres/{cid_a}/employees", headers=h_emp_a).status_code == 403
    assert client.get(f"/api/v1/centres/{cid_a}/employees", headers=h_ca_b).status_code == 403
    assert client.patch(
        f"/api/v1/centres/{cid_a}/employees/{actors['emp_a'].id}",
        json={"is_active": False},
        headers=h_ca_b,
    ).status_code == 403

    # Account requests & user status
    assert client.get("/api/v1/account-requests", headers=h_cit).status_code == 403
    assert client.patch(
        f"/api/v1/users/{actors['cit_1'].id}/status",
        json={"is_active": False},
        headers=h_cit,
    ).status_code == 403
    assert client.patch(
        f"/api/v1/users/{actors['cit_1'].id}/status",
        json={"is_active": False},
        headers=h_emp_a,
    ).status_code == 403

    # Global services catalogue mutations (sysadmin only)
    svc_payload = {
        "name": "Sysadmin Service",
        "code": f"SYS-{uuid4().hex[:6]}",
        "description": "Test",
        "service_type": "B",
        "base_fee": 100,
        "retention_days": 30,
    }
    assert client.post("/api/v1/services/", json=svc_payload, headers=h_cit).status_code == 403
    assert client.post("/api/v1/services/", json=svc_payload, headers=h_emp_a).status_code == 403
    assert client.post("/api/v1/services/", json=svc_payload, headers=h_ca_a).status_code == 403
    assert client.patch(f"/api/v1/services/{sid}", json={"name": "Blocked"}, headers=h_ca_a).status_code == 403
    assert client.post("/api/v1/services/", json=svc_payload, headers=h_sys).status_code in (200, 201)


def test_audit_escalations_notifications_and_tickets_permissions(
    client: TestClient, db_session: Session
) -> None:
    actors = _setup_actors(db_session)

    notif_cit_2 = Notification(
        id=uuid4(),
        user_id=actors["cit_2"].id,
        title="Private",
        body="Secret",
        event_type="info",
        is_read=False,
    )
    ticket_cit_2 = SupportTicket(
        id=uuid4(),
        citizen_id=actors["cit_2"].id,
        subject="Private ticket",
        description="Cannot read",
        status="OPEN",
    )
    db_session.add_all([notif_cit_2, ticket_cit_2])
    db_session.commit()

    h_cit_1 = _login(client, actors["cit_1"].email, "Pass123!")
    h_emp_a = _login(client, actors["emp_a"].email, "Pass123!")
    h_ca_a = _login(client, actors["cadmin_a"].email, "Pass123!")

    # Audit logs: citizen and employee denied
    assert client.get("/api/v1/audit/", headers=h_cit_1).status_code == 403
    assert client.get("/api/v1/audit/", headers=h_emp_a).status_code == 403
    assert client.get("/api/v1/audit/", headers=h_ca_a).status_code == 200

    # Escalations: citizen and employee denied
    assert client.get("/api/v1/escalations/", headers=h_cit_1).status_code == 403
    assert client.get("/api/v1/escalations/", headers=h_emp_a).status_code == 403

    # Notifications: cross-user read mark denied
    r_notif = client.post(f"/api/v1/notifications/{notif_cit_2.id}/read", headers=h_cit_1)
    assert r_notif.status_code in (403, 404)

    # Support tickets: cross-citizen detail denied, citizen cannot change status
    assert client.get(f"/api/v1/tickets/{ticket_cit_2.id}", headers=h_cit_1).status_code in (403, 404)
    assert (
        client.post(
            f"/api/v1/tickets/{ticket_cit_2.id}/status",
            json={"status": "RESOLVED"},
            headers=h_cit_1,
        ).status_code
        == 403
    )


def test_stable_error_codes_on_common_failures(client: TestClient, db_session: Session) -> None:
    actors = _setup_actors(db_session)
    h_cit = _login(client, actors["cit_1"].email, "Pass123!")
    h_sys = _login(client, actors["sysadmin"].email, "Pass123!")

    # 401 login failure
    r_401 = client.post(
        "/api/v1/auth/login",
        data={"username": actors["cit_1"].email, "password": "wrong-password"},
    )
    assert r_401.status_code == 401
    assert r_401.json()["error_code"] == "AUTH_INVALID_CREDENTIALS"

    # 422 validation failure
    r_422 = client.post("/api/v1/auth/register", json={"email": "not-an-email"})
    assert r_422.status_code == 422
    assert r_422.json()["error_code"] == "VALIDATION_ERROR"

    # 403 forbidden
    r_403 = client.get("/api/v1/audit/", headers=h_cit)
    assert r_403.status_code == 403
    assert r_403.json()["error_code"] == "FORBIDDEN"

    # 404 not found
    r_404 = client.get("/api/v1/public/track/NONEXISTENT-CODE-999")
    assert r_404.status_code == 404
    assert r_404.json()["error_code"] == "TRACKING_NOT_FOUND"

    # 409 conflict (duplicate centre code)
    dup_payload = {
        "name": "Dup Centre",
        "code": actors["centre_a"].code,
        "address_text": "Addr",
        "district": "Ernakulam",
    }
    r_409 = client.post("/api/v1/centres/", json=dup_payload, headers=h_sys)
    assert r_409.status_code == 409
    assert r_409.json()["error_code"] == "CONFLICT"


def test_health_and_api_health_run_db_query(client: TestClient) -> None:
    r1 = client.get("/health")
    assert r1.status_code == 200
    assert r1.json() == {"status": "ok"}

    r2 = client.get("/api/health")
    assert r2.status_code == 200
    assert r2.json() == {"status": "ok"}
