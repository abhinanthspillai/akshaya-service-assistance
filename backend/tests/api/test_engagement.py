from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.assignment import RequestAssignment
from app.models.centre import AkshayaCentre
from app.models.interaction import RequestInteraction
from app.models.notification import Notification
from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile
from app.models.request import ServiceRequest
from app.models.service import Service, ServiceInteractionRequirement
from app.models.user import User
from app.models.vault import VaultDocument


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_reminders_idempotent_ratings_and_scorecard_privacy(
    client: TestClient, db_session: Session
) -> None:
    pw_hash = get_password_hash("Pass123!")

    centre_a = AkshayaCentre(
        id=uuid4(),
        name="Scorecard Centre A",
        code=f"SCA-{uuid4().hex[:6]}",
        address_text="Addr A",
        district="Ernakulam",
        is_active=True,
    )
    centre_b = AkshayaCentre(
        id=uuid4(),
        name="Scorecard Centre B",
        code=f"SCB-{uuid4().hex[:6]}",
        address_text="Addr B",
        district="Kottayam",
        is_active=True,
    )
    db_session.add_all([centre_a, centre_b])
    db_session.flush()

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
    emp_a = User(
        id=uuid4(),
        email=f"emp_a_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_employee",
        is_active=True,
    )
    cadmin_a = User(
        id=uuid4(),
        email=f"cadmin_a_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_administrator",
        is_active=True,
    )
    cadmin_b = User(
        id=uuid4(),
        email=f"cadmin_b_{uuid4().hex[:6]}@example.com",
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
    db_session.add_all([cit1, cit2, emp_a, cadmin_a, cadmin_b, sysadmin])
    db_session.flush()

    db_session.add(CitizenProfile(user_id=cit1.id, full_name="Cit 1"))
    db_session.add(CitizenProfile(user_id=cit2.id, full_name="Cit 2"))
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
    db_session.add(CentreAdministrator(user_id=cadmin_a.id, centre_id=centre_a.id, full_name="Mgr A"))
    db_session.add(CentreAdministrator(user_id=cadmin_b.id, centre_id=centre_b.id, full_name="Mgr B"))

    service = Service(
        id=uuid4(),
        code=f"SRV-{uuid4().hex[:6]}",
        name="Caste Certificate",
        service_type="B",
        base_fee=0,
        is_active=True,
    )
    db_session.add(service)
    db_session.flush()

    int_req = ServiceInteractionRequirement(
        id=uuid4(),
        service_id=service.id,
        name="VISIT",
        is_mandatory=True,
    )
    db_session.add(int_req)
    db_session.flush()

    now = datetime.now(tz=UTC)
    # Seed reminder targets
    req_visit = ServiceRequest(
        id=uuid4(),
        citizen_id=cit1.id,
        service_id=service.id,
        selected_centre_id=centre_a.id,
        status="INTERACTION_SCHEDULED",
        service_type_snapshot="B",
        service_name_snapshot="Caste Certificate",
    )
    req_pay = ServiceRequest(
        id=uuid4(),
        citizen_id=cit1.id,
        service_id=service.id,
        selected_centre_id=centre_a.id,
        status="PAYMENT_PENDING",
        service_type_snapshot="B",
        service_name_snapshot="Caste Certificate",
    )
    req_corr = ServiceRequest(
        id=uuid4(),
        citizen_id=cit1.id,
        service_id=service.id,
        selected_centre_id=centre_a.id,
        status="CORRECTION_REQUIRED",
        service_type_snapshot="B",
        service_name_snapshot="Caste Certificate",
    )
    db_session.add_all([req_visit, req_pay, req_corr])
    db_session.flush()

    db_session.add(
        RequestInteraction(
            id=uuid4(),
            request_id=req_visit.id,
            requirement_id=int_req.id,
            requested_by_id=emp_a.id,
            status="SCHEDULED",
            reason="Visit",
            scheduled_at=now + timedelta(hours=6),
        )
    )
    db_session.add(
        VaultDocument(
            id=uuid4(),
            user_id=cit1.id,
            document_type="Income Certificate",
            storage_key="vault/fake.pdf",
            original_filename="fake.pdf",
            content_type="application/pdf",
            size_bytes=123,
            sha256="a" * 64,
            expiry_date=date.today() + timedelta(days=10),
        )
    )

    # Seed 4 completed requests (below threshold of 5 -> "not enough data")
    completed_reqs: list[ServiceRequest] = []
    for i in range(4):
        cr = ServiceRequest(
            id=uuid4(),
            citizen_id=cit1.id,
            service_id=service.id,
            selected_centre_id=centre_a.id,
            status="COMPLETED",
            service_type_snapshot="B",
            service_name_snapshot="Caste Certificate",
            submitted_at=now - timedelta(hours=24),
            completed_at=now - timedelta(hours=2),
        )
        completed_reqs.append(cr)
        db_session.add(cr)
        db_session.flush()
        db_session.add(
            RequestAssignment(
                id=uuid4(),
                request_id=cr.id,
                employee_id=emp_a.id,
                is_active=True,
                assigned_at=now - timedelta(hours=20),
            )
        )
    db_session.commit()

    cit1_headers = _login(client, cit1.email, "Pass123!")
    cit2_headers = _login(client, cit2.email, "Pass123!")
    emp_a_headers = _login(client, emp_a.email, "Pass123!")
    cadmin_a_headers = _login(client, cadmin_a.email, "Pass123!")
    cadmin_b_headers = _login(client, cadmin_b.email, "Pass123!")
    sys_headers = _login(client, sysadmin.email, "Pass123!")

    # 1. Reminders: only sysadmin can trigger; second run sends 0 duplicates
    assert client.post("/api/v1/analytics/reminders/run", headers=cit1_headers).status_code == 403
    r_rem1 = client.post("/api/v1/analytics/reminders/run", headers=sys_headers)
    assert r_rem1.status_code == 200, r_rem1.text
    assert r_rem1.json()["total_sent"] == 4

    r_rem2 = client.post("/api/v1/analytics/reminders/run", headers=sys_headers)
    assert r_rem2.status_code == 200
    assert r_rem2.json()["total_sent"] == 0

    notif_count = db_session.scalar(
        select(func.count(Notification.id)).where(Notification.user_id == cit1.id)
    )
    assert notif_count == 4

    # 2. Ratings: non-owner denied, non-completed denied, duplicate denied
    assert (
        client.post(
            f"/api/v1/requests/{req_pay.id}/rating",
            headers=cit1_headers,
            json={"rating": 5},
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"/api/v1/requests/{completed_reqs[0].id}/rating",
            headers=cit2_headers,
            json={"rating": 5},
        ).status_code
        == 403
    )
    r_rate = client.post(
        f"/api/v1/requests/{completed_reqs[0].id}/rating",
        headers=cit1_headers,
        json={"rating": 5, "comment": "Very helpful"},
    )
    assert r_rate.status_code == 201, r_rate.text
    assert (
        client.post(
            f"/api/v1/requests/{completed_reqs[0].id}/rating",
            headers=cit1_headers,
            json={"rating": 4},
        ).status_code
        == 409
    )

    # 3. Scorecard below threshold (< 5 completed) -> "not enough data"
    sc_low = client.get(f"/api/v1/centres/{centre_a.id}/scorecard", headers=cit1_headers).json()
    assert sc_low["has_enough_data"] is False
    assert sc_low["message"] == "not enough data"
    assert sc_low["staff_metrics"] is None

    # Add 5th completed request -> threshold met
    cr5 = ServiceRequest(
        id=uuid4(),
        citizen_id=cit1.id,
        service_id=service.id,
        selected_centre_id=centre_a.id,
        status="CLOSED",
        service_type_snapshot="B",
        service_name_snapshot="Caste Certificate",
        submitted_at=now - timedelta(hours=10),
        completed_at=now - timedelta(hours=2),
    )
    db_session.add(cr5)
    db_session.commit()

    # Citizen, employee, and other-centre admin do NOT see staff_metrics
    for h in (cit1_headers, emp_a_headers, cadmin_b_headers):
        sc = client.get(f"/api/v1/centres/{centre_a.id}/scorecard", headers=h).json()
        assert sc["has_enough_data"] is True
        assert sc["average_rating"] == 5.0
        assert sc["on_time_rate"] == 100.0
        assert sc["staff_metrics"] is None

    # Same-centre Manager & System Admin DO see staff_metrics
    for h in (cadmin_a_headers, sys_headers):
        sc_mgr = client.get(f"/api/v1/centres/{centre_a.id}/scorecard", headers=h).json()
        assert sc_mgr["staff_metrics"] is not None
        assert len(sc_mgr["staff_metrics"]) == 1
        assert sc_mgr["staff_metrics"][0]["full_name"] == "Emp A"
        assert sc_mgr["staff_metrics"][0]["average_rating"] == 5.0
