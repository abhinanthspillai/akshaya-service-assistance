from datetime import date, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.centre import AkshayaCentre
from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile
from app.models.service import (
    CentreSupportedService,
    Service,
    ServiceInteractionRequirement,
)
from app.models.user import User


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _setup_visit_slot_scenario(db: Session) -> dict:
    pw_hash = get_password_hash("Pass123!")

    centre_a = AkshayaCentre(
        id=uuid4(),
        name="Centre A",
        code=f"CA-{uuid4().hex[:6]}",
        address_text="Addr A",
        district="Ernakulam",
        is_active=True,
    )
    centre_b = AkshayaCentre(
        id=uuid4(),
        name="Centre B",
        code=f"CB-{uuid4().hex[:6]}",
        address_text="Addr B",
        district="Thrissur",
        is_active=True,
    )
    db.add_all([centre_a, centre_b])
    db.flush()

    cadmin_a = User(
        id=uuid4(),
        email=f"cadmin_a_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_administrator",
        is_active=True,
    )
    emp_a = User(
        id=uuid4(),
        email=f"emp_a_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="centre_employee",
        is_active=True,
    )
    citizen = User(
        id=uuid4(),
        email=f"cit_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="citizen",
        is_active=True,
    )
    other_citizen = User(
        id=uuid4(),
        email=f"cit2_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="citizen",
        is_active=True,
    )
    db.add_all([cadmin_a, emp_a, citizen, other_citizen])
    db.flush()

    db.add(CentreAdministrator(user_id=cadmin_a.id, centre_id=centre_a.id, full_name="Centre Admin A"))
    db.add(
        EmployeeProfile(
            user_id=emp_a.id,
            centre_id=centre_a.id,
            full_name="Employee A",
            approval_status="APPROVED",
            is_available=True,
            max_active_requests=10,
        )
    )
    db.add(CitizenProfile(user_id=citizen.id, full_name="Citizen One"))
    db.add(CitizenProfile(user_id=other_citizen.id, full_name="Citizen Two"))

    service = Service(
        id=uuid4(),
        code=f"SRV-{uuid4().hex[:6]}",
        name="Passport Assistance",
        service_type="B",
        description="Test service",
        base_fee=100,
        is_active=True,
    )
    db.add(service)
    db.flush()

    db.add(
        CentreSupportedService(
            centre_id=centre_a.id,
            service_id=service.id,
            is_active=True,
            centre_fee_override=100,
        )
    )
    req_item = ServiceInteractionRequirement(
        id=uuid4(),
        service_id=service.id,
        name="BIOMETRIC",
        description="Biometric verification at centre",
        is_mandatory=True,
    )
    db.add(req_item)
    db.commit()

    return {
        "centre_a": centre_a,
        "centre_b": centre_b,
        "cadmin_a_email": cadmin_a.email,
        "emp_a_email": emp_a.email,
        "citizen_email": citizen.email,
        "other_citizen_email": other_citizen.email,
        "service": service,
        "interaction_req": req_item,
    }


def test_visit_slot_booking_and_third_postponement_cancellation(
    client: TestClient, db_session: Session
) -> None:
    ctx = _setup_visit_slot_scenario(db_session)
    cadmin_headers = _login(client, ctx["cadmin_a_email"], "Pass123!")
    emp_headers = _login(client, ctx["emp_a_email"], "Pass123!")
    cit_headers = _login(client, ctx["citizen_email"], "Pass123!")
    other_headers = _login(client, ctx["other_citizen_email"], "Pass123!")

    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    # Centre admin cannot create slot for another centre
    r_forbidden = client.post(
        f"/api/v1/centres/{ctx['centre_b'].id}/visit-slots",
        headers=cadmin_headers,
        json={
            "slot_date": tomorrow,
            "start_time": "09:00:00",
            "end_time": "10:00:00",
            "capacity": 2,
        },
    )
    assert r_forbidden.status_code == 403

    # Centre admin creates 2 slots for Centre A
    s1 = client.post(
        f"/api/v1/centres/{ctx['centre_a'].id}/visit-slots",
        headers=cadmin_headers,
        json={
            "slot_date": tomorrow,
            "start_time": "10:00:00",
            "end_time": "11:00:00",
            "capacity": 1,
        },
    )
    assert s1.status_code == 201, s1.text
    slot1_id = s1.json()["id"]

    s2 = client.post(
        f"/api/v1/centres/{ctx['centre_a'].id}/visit-slots",
        headers=cadmin_headers,
        json={
            "slot_date": tomorrow,
            "start_time": "11:00:00",
            "end_time": "12:00:00",
            "capacity": 2,
        },
    )
    assert s2.status_code == 201, s2.text
    slot2_id = s2.json()["id"]

    # Create & submit request -> accept -> start-review -> require-interaction
    r_create = client.post(
        "/api/v1/requests/",
        headers=cit_headers,
        json={"service_id": str(ctx["service"].id), "notes": "Need biometric"},
    )
    assert r_create.status_code == 201
    req_id = r_create.json()["id"]

    assert (
        client.post(
            f"/api/v1/requests/{req_id}/select-centre",
            headers=cit_headers,
            json={"centre_id": str(ctx["centre_a"].id)},
        ).status_code
        == 200
    )
    assert (
        client.post(f"/api/v1/requests/{req_id}/submit", headers=cit_headers).status_code == 200
    )
    assert (
        client.post(f"/api/v1/requests/{req_id}/accept", headers=emp_headers).status_code == 200
    )
    assert (
        client.post(f"/api/v1/requests/{req_id}/start-review", headers=emp_headers).status_code
        == 200
    )

    r_req_int = client.post(
        f"/api/v1/requests/{req_id}/require-interaction",
        headers=emp_headers,
        json={
            "requirement_id": str(ctx["interaction_req"].id),
            "reason": "Please visit for biometric",
        },
    )
    assert r_req_int.status_code == 201, r_req_int.text
    interaction_id = r_req_int.json()["id"]

    # Other citizen cannot book slot for this request
    r_other_book = client.post(
        f"/api/v1/requests/{req_id}/interactions/book-slot",
        headers=other_headers,
        json={"interaction_id": interaction_id, "slot_id": slot1_id},
    )
    assert r_other_book.status_code == 403

    # Citizen books slot 1
    r_book = client.post(
        f"/api/v1/requests/{req_id}/interactions/book-slot",
        headers=cit_headers,
        json={"interaction_id": interaction_id, "slot_id": slot1_id},
    )
    assert r_book.status_code == 200, r_book.text
    assert r_book.json()["status"] == "SCHEDULED"
    assert r_book.json()["slot_id"] == slot1_id

    # Verify slot 1 is now full and hidden from available_only=True
    slots_avail = client.get(
        f"/api/v1/centres/{ctx['centre_a'].id}/visit-slots",
        headers=cit_headers,
        params={"available_only": True},
    )
    assert slots_avail.status_code == 200
    assert all(s["id"] != slot1_id for s in slots_avail.json())

    # Postponement #1 -> slot 2
    p1 = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/postpone",
        headers=cit_headers,
        json={"new_slot_id": slot2_id, "reason": "Conflict #1"},
    )
    assert p1.status_code == 200, p1.text
    assert p1.json()["postpone_count"] == 1
    assert p1.json()["slot_id"] == slot2_id

    # Postponement #2 -> slot 1 (which was released!)
    p2 = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/postpone",
        headers=cit_headers,
        json={"new_slot_id": slot1_id, "reason": "Conflict #2"},
    )
    assert p2.status_code == 200, p2.text
    assert p2.json()["postpone_count"] == 2
    assert p2.json()["slot_id"] == slot1_id

    # Postponement #3 -> auto-cancels request per interim default
    p3 = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/postpone",
        headers=cit_headers,
        json={"reason": "Conflict #3"},
    )
    assert p3.status_code == 200, p3.text
    assert p3.json()["postpone_count"] == 3
    assert p3.json()["status"] == "CANCELLED"
    assert p3.json()["slot_id"] is None

    # Verify request is now CANCELLED
    req_detail = client.get(f"/api/v1/requests/{req_id}", headers=cit_headers)
    assert req_detail.status_code == 200
    assert req_detail.json()["status"] == "CANCELLED"
