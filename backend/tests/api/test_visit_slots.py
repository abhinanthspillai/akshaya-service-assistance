from datetime import date, timedelta
from decimal import Decimal
import json
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.centre import AkshayaCentre
from app.models.payment import RequestPayment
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
    cadmin_b = User(
        id=uuid4(),
        email=f"cadmin_b_{uuid4().hex[:6]}@example.com",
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
    db.add_all([cadmin_a, cadmin_b, emp_a, citizen, other_citizen])
    db.flush()

    db.add(CentreAdministrator(user_id=cadmin_a.id, centre_id=centre_a.id, full_name="Centre Admin A"))
    db.add(CentreAdministrator(user_id=cadmin_b.id, centre_id=centre_b.id, full_name="Centre Admin B"))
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
        "cadmin_b_email": cadmin_b.email,
        "emp_a_email": emp_a.email,
        "citizen_email": citizen.email,
        "other_citizen_email": other_citizen.email,
        "service": service,
        "interaction_req": req_item,
    }


def test_visit_slot_postponement_limit_and_manager_reschedule(
    client: TestClient, db_session: Session
) -> None:
    ctx = _setup_visit_slot_scenario(db_session)
    cadmin_a_headers = _login(client, ctx["cadmin_a_email"], "Pass123!")
    cadmin_b_headers = _login(client, ctx["cadmin_b_email"], "Pass123!")
    emp_headers = _login(client, ctx["emp_a_email"], "Pass123!")
    cit_headers = _login(client, ctx["citizen_email"], "Pass123!")
    other_headers = _login(client, ctx["other_citizen_email"], "Pass123!")

    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    # Centre admin cannot create slot for another centre
    r_forbidden = client.post(
        f"/api/v1/centres/{ctx['centre_b'].id}/visit-slots",
        headers=cadmin_a_headers,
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
        headers=cadmin_a_headers,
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
        headers=cadmin_a_headers,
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
    assert client.post(f"/api/v1/requests/{req_id}/submit", headers=cit_headers).status_code == 200
    assert client.post(f"/api/v1/requests/{req_id}/accept", headers=emp_headers).status_code == 200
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

    # Postponement #1 -> slot 2
    p1 = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/postpone",
        headers=cit_headers,
        json={"new_slot_id": slot2_id, "reason": "Conflict #1"},
    )
    assert p1.status_code == 200, p1.text
    assert p1.json()["postpone_count"] == 1

    # Postponement #2 -> slot 1
    p2 = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/postpone",
        headers=cit_headers,
        json={"new_slot_id": slot1_id, "reason": "Conflict #2"},
    )
    assert p2.status_code == 200, p2.text
    assert p2.json()["postpone_count"] == 2

    # Postponement #3 -> allowed! Request remains INTERACTION_SCHEDULED
    p3 = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/postpone",
        headers=cit_headers,
        json={"new_slot_id": slot2_id, "reason": "Conflict #3"},
    )
    assert p3.status_code == 200, p3.text
    assert p3.json()["postpone_count"] == 3
    assert p3.json()["status"] == "SCHEDULED"

    # 4th postponement attempt is blocked (409)
    p4 = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/postpone",
        headers=cit_headers,
        json={"new_slot_id": slot1_id, "reason": "Conflict #4"},
    )
    assert p4.status_code == 409

    # Staff marks slot MISSED -> goes to Manager decision
    r_missed = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/outcome",
        headers=emp_headers,
        json={"outcome": "MISSED", "note": "Citizen did not show up"},
    )
    assert r_missed.status_code == 200, r_missed.text
    assert r_missed.json()["status"] == "MISSED"

    # Cross-centre Manager cannot decide
    r_cross_mgr = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/manager-decision",
        headers=cadmin_b_headers,
        json={"decision": "RESCHEDULE", "new_slot_id": slot1_id},
    )
    assert r_cross_mgr.status_code == 403

    # Same-centre Manager reschedules missed slot
    r_mgr_resched = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/manager-decision",
        headers=cadmin_a_headers,
        json={"decision": "RESCHEDULE", "new_slot_id": slot1_id, "reason": "Final chance"},
    )
    assert r_mgr_resched.status_code == 200, r_mgr_resched.text
    assert r_mgr_resched.json()["status"] == "SCHEDULED"
    assert r_mgr_resched.json()["slot_id"] == slot1_id


def test_missed_slot_counts_as_postponement_and_manager_cancel_creates_refund(
    client: TestClient, db_session: Session
) -> None:
    ctx = _setup_visit_slot_scenario(db_session)
    cadmin_a_headers = _login(client, ctx["cadmin_a_email"], "Pass123!")
    emp_headers = _login(client, ctx["emp_a_email"], "Pass123!")
    cit_headers = _login(client, ctx["citizen_email"], "Pass123!")

    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    s1 = client.post(
        f"/api/v1/centres/{ctx['centre_a'].id}/visit-slots",
        headers=cadmin_a_headers,
        json={
            "slot_date": tomorrow,
            "start_time": "14:00:00",
            "end_time": "15:00:00",
            "capacity": 1,
        },
    )
    assert s1.status_code == 201
    slot1_id = s1.json()["id"]

    r_create = client.post(
        "/api/v1/requests/",
        headers=cit_headers,
        json={"service_id": str(ctx["service"].id), "notes": "With payment"},
    )
    req_id = r_create.json()["id"]
    client.post(
        f"/api/v1/requests/{req_id}/select-centre",
        headers=cit_headers,
        json={"centre_id": str(ctx["centre_a"].id)},
    )
    client.post(f"/api/v1/requests/{req_id}/submit", headers=cit_headers)
    client.post(f"/api/v1/requests/{req_id}/accept", headers=emp_headers)
    client.post(f"/api/v1/requests/{req_id}/start-review", headers=emp_headers)

    # Seed a CONFIRMED payment to verify 6.4 refund creation on Manager cancellation
    orig_payment = RequestPayment(
        id=uuid4(),
        request_id=UUID(req_id),
        amount=Decimal("100.00"),
        currency="INR",
        status="CONFIRMED",
        provider="mock",
        provider_reference=f"pay_{uuid4().hex[:8]}",
    )
    db_session.add(orig_payment)
    db_session.commit()

    r_req_int = client.post(
        f"/api/v1/requests/{req_id}/require-interaction",
        headers=emp_headers,
        json={"requirement_id": str(ctx["interaction_req"].id), "reason": "Visit required"},
    )
    interaction_id = r_req_int.json()["id"]

    client.post(
        f"/api/v1/requests/{req_id}/interactions/book-slot",
        headers=cit_headers,
        json={"interaction_id": interaction_id, "slot_id": slot1_id},
    )

    # Missed slot without postponement counts as 1 postponement
    r_missed = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/outcome",
        headers=emp_headers,
        json={"outcome": "MISSED", "note": "No show"},
    )
    assert r_missed.status_code == 200
    assert r_missed.json()["postpone_count"] == 1

    # Manager decides to CANCEL -> treated as citizen cancellation at stage 3 (Ready for Visit)
    r_mgr_cancel = client.post(
        f"/api/v1/requests/{req_id}/interactions/{interaction_id}/manager-decision",
        headers=cadmin_a_headers,
        json={"decision": "CANCEL", "reason": "Citizen unreachable after missed slot"},
    )
    assert r_mgr_cancel.status_code == 200, r_mgr_cancel.text
    assert r_mgr_cancel.json()["status"] == "CANCELLED"

    req_detail = client.get(f"/api/v1/requests/{req_id}", headers=cit_headers)
    assert req_detail.json()["status"] == "CANCELLED"

    # Original payment preserved + separate refund record created
    payments = db_session.scalars(
        select(RequestPayment).where(RequestPayment.request_id == UUID(req_id))
    ).all()
    assert len(payments) == 2
    refunds = [p for p in payments if p.provider == "refund"]
    assert len(refunds) == 1
    meta = json.loads(refunds[0].components_json or "{}")
    assert meta["stage_reached"] == 3
    assert meta["refund_amount"] == "100.00"
    assert meta["original_payment_id"] == str(orig_payment.id)
