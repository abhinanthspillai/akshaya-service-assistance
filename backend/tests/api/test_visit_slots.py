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


def _next_working_day(from_date: date | None = None) -> date:
    d = (from_date or date.today()) + timedelta(days=1)
    while d.weekday() == 6:  # skip Sunday
        d += timedelta(days=1)
    return d


def _next_sunday(from_date: date | None = None) -> date:
    d = (from_date or date.today()) + timedelta(days=1)
    while d.weekday() != 6:
        d += timedelta(days=1)
    return d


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
    emp_b = User(
        id=uuid4(),
        email=f"emp_b_{uuid4().hex[:6]}@example.com",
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
    citizen2 = User(
        id=uuid4(),
        email=f"cit2_{uuid4().hex[:6]}@example.com",
        password_hash=pw_hash,
        role="citizen",
        is_active=True,
    )
    db.add_all([cadmin_a, cadmin_b, emp_a, emp_b, citizen, citizen2])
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
    db.add(
        EmployeeProfile(
            user_id=emp_b.id,
            centre_id=centre_b.id,
            full_name="Employee B",
            approval_status="APPROVED",
            is_available=True,
            max_active_requests=10,
        )
    )
    db.add(CitizenProfile(user_id=citizen.id, full_name="Citizen One"))
    db.add(CitizenProfile(user_id=citizen2.id, full_name="Citizen Two"))

    service = Service(
        id=uuid4(),
        code=f"SRV-{uuid4().hex[:6]}",
        name="Passport Assistance",
        service_type="B",
        description="Test service",
        base_fee=0,
        is_active=True,
    )
    db.add(service)
    db.flush()

    db.add(
        CentreSupportedService(
            centre_id=centre_a.id,
            service_id=service.id,
            is_active=True,
            centre_fee_override=0,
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
        "emp_a_id": str(emp_a.id),
        "emp_a_email": emp_a.email,
        "emp_b_id": str(emp_b.id),
        "emp_b_email": emp_b.email,
        "citizen_email": citizen.email,
        "citizen2_email": citizen2.email,
        "service": service,
        "interaction_req": req_item,
    }


def _create_interaction_request(
    client: TestClient,
    cit_headers: dict[str, str],
    emp_headers: dict[str, str],
    centre_id: str,
    service_id: str,
    requirement_id: str,
) -> tuple[str, str]:
    r_create = client.post(
        "/api/v1/requests/",
        headers=cit_headers,
        json={"service_id": service_id, "notes": "Need biometric"},
    )
    assert r_create.status_code == 201
    req_id = r_create.json()["id"]

    assert (
        client.post(
            f"/api/v1/requests/{req_id}/select-centre",
            headers=cit_headers,
            json={"centre_id": centre_id},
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
        json={"requirement_id": requirement_id, "reason": "Biometric check"},
    )
    assert r_req_int.status_code == 201, r_req_int.text
    return req_id, r_req_int.json()["id"]


def test_section10_allot_slot_permissions_settings_double_booking_and_attended(
    client: TestClient, db_session: Session
) -> None:
    ctx = _setup_visit_slot_scenario(db_session)
    cadmin_a_headers = _login(client, ctx["cadmin_a_email"], "Pass123!")
    cadmin_b_headers = _login(client, ctx["cadmin_b_email"], "Pass123!")
    emp_a_headers = _login(client, ctx["emp_a_email"], "Pass123!")
    emp_b_headers = _login(client, ctx["emp_b_email"], "Pass123!")
    cit_headers = _login(client, ctx["citizen_email"], "Pass123!")
    cit2_headers = _login(client, ctx["citizen2_email"], "Pass123!")

    # Cross-centre slot settings update is denied
    assert (
        client.put(
            f"/api/v1/centres/{ctx['centre_b'].id}/slot-settings",
            headers=cadmin_a_headers,
            json={
                "working_days": [0, 1, 2, 3, 4],
                "start_time": "09:30:00",
                "end_time": "17:00:00",
                "slot_length_minutes": 15,
            },
        ).status_code
        == 403
    )

    # Manager configures slot settings for Centre A
    r_set = client.put(
        f"/api/v1/centres/{ctx['centre_a'].id}/slot-settings",
        headers=cadmin_a_headers,
        json={
            "working_days": [0, 1, 2, 3, 4, 5],
            "start_time": "09:30:00",
            "end_time": "17:00:00",
            "slot_length_minutes": 15,
        },
    )
    assert r_set.status_code == 200, r_set.text

    req1_id, int1_id = _create_interaction_request(
        client,
        cit_headers,
        emp_a_headers,
        str(ctx["centre_a"].id),
        str(ctx["service"].id),
        str(ctx["interaction_req"].id),
    )
    req2_id, int2_id = _create_interaction_request(
        client,
        cit2_headers,
        emp_a_headers,
        str(ctx["centre_a"].id),
        str(ctx["service"].id),
        str(ctx["interaction_req"].id),
    )

    work_day = _next_working_day().isoformat()
    sunday = _next_sunday().isoformat()

    # Citizen cannot allot a slot (403)
    assert (
        client.post(
            f"/api/v1/requests/{req1_id}/interactions/allot-slot",
            headers=cit_headers,
            json={
                "interaction_id": int1_id,
                "slot_date": work_day,
                "start_time": "10:00:00",
                "attending_staff_id": ctx["emp_a_id"],
            },
        ).status_code
        == 403
    )

    # Cross-centre employee and cross-centre admin cannot allot (403)
    assert (
        client.post(
            f"/api/v1/requests/{req1_id}/interactions/allot-slot",
            headers=emp_b_headers,
            json={
                "interaction_id": int1_id,
                "slot_date": work_day,
                "start_time": "10:00:00",
                "attending_staff_id": ctx["emp_a_id"],
            },
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/v1/requests/{req1_id}/interactions/allot-slot",
            headers=cadmin_b_headers,
            json={
                "interaction_id": int1_id,
                "slot_date": work_day,
                "start_time": "10:00:00",
                "attending_staff_id": ctx["emp_a_id"],
            },
        ).status_code
        == 403
    )

    # Rejects outside working days (Sunday) and outside working hours (18:00)
    assert (
        client.post(
            f"/api/v1/requests/{req1_id}/interactions/allot-slot",
            headers=emp_a_headers,
            json={
                "interaction_id": int1_id,
                "slot_date": sunday,
                "start_time": "10:00:00",
                "attending_staff_id": ctx["emp_a_id"],
            },
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"/api/v1/requests/{req1_id}/interactions/allot-slot",
            headers=emp_a_headers,
            json={
                "interaction_id": int1_id,
                "slot_date": work_day,
                "start_time": "18:00:00",
                "attending_staff_id": ctx["emp_a_id"],
            },
        ).status_code
        == 422
    )

    # Rejects attending staff from another centre (422)
    assert (
        client.post(
            f"/api/v1/requests/{req1_id}/interactions/allot-slot",
            headers=emp_a_headers,
            json={
                "interaction_id": int1_id,
                "slot_date": work_day,
                "start_time": "10:00:00",
                "attending_staff_id": ctx["emp_b_id"],
            },
        ).status_code
        == 422
    )

    # Staff allots slot for Request 1
    r_allot1 = client.post(
        f"/api/v1/requests/{req1_id}/interactions/allot-slot",
        headers=emp_a_headers,
        json={
            "interaction_id": int1_id,
            "slot_date": work_day,
            "start_time": "10:00:00",
            "attending_staff_id": ctx["emp_a_id"],
        },
    )
    assert r_allot1.status_code == 200, r_allot1.text
    assert r_allot1.json()["status"] == "SCHEDULED"
    assert r_allot1.json()["attending_staff_name"] == "Employee A"

    # Double-booking same staff at same date/time (or overlapping 10:05) is rejected with 409
    r_double = client.post(
        f"/api/v1/requests/{req2_id}/interactions/allot-slot",
        headers=emp_a_headers,
        json={
            "interaction_id": int2_id,
            "slot_date": work_day,
            "start_time": "10:05:00",
            "attending_staff_id": ctx["emp_a_id"],
        },
    )
    assert r_double.status_code == 409

    # Staff marks Request 1 visit COMPLETED -> UNDER_REVIEW -> can mark-ready, start-processing, complete
    r_att = client.post(
        f"/api/v1/requests/{req1_id}/interactions/{int1_id}/outcome",
        headers=emp_a_headers,
        json={"outcome": "COMPLETED", "note": "Biometric captured"},
    )
    assert r_att.status_code == 200
    assert (
        client.post(f"/api/v1/requests/{req1_id}/mark-ready", headers=emp_a_headers).status_code
        == 200
    )
    assert (
        client.post(
            f"/api/v1/requests/{req1_id}/start-processing", headers=emp_a_headers
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/api/v1/requests/{req1_id}/complete",
            headers=emp_a_headers,
            json={"remarks": "Completed after visit"},
        ).status_code
        == 200
    )


def test_postpone_returns_to_staff_reallot_limit_and_manager_decision(
    client: TestClient, db_session: Session
) -> None:
    ctx = _setup_visit_slot_scenario(db_session)
    cadmin_a_headers = _login(client, ctx["cadmin_a_email"], "Pass123!")
    emp_a_headers = _login(client, ctx["emp_a_email"], "Pass123!")
    cit_headers = _login(client, ctx["citizen_email"], "Pass123!")

    req_id, int_id = _create_interaction_request(
        client,
        cit_headers,
        emp_a_headers,
        str(ctx["centre_a"].id),
        str(ctx["service"].id),
        str(ctx["interaction_req"].id),
    )
    work_day = _next_working_day().isoformat()

    # Initial allotment + 3 postponements (each sends back to INTERACTION_REQUIRED for staff re-allot)
    for idx, t_str in enumerate(["10:00:00", "11:00:00", "12:00:00"], start=1):
        r_a = client.post(
            f"/api/v1/requests/{req_id}/interactions/allot-slot",
            headers=emp_a_headers,
            json={
                "interaction_id": int_id,
                "slot_date": work_day,
                "start_time": t_str,
                "attending_staff_id": ctx["emp_a_id"],
            },
        )
        assert r_a.status_code == 200, r_a.text

        r_p = client.post(
            f"/api/v1/requests/{req_id}/interactions/{int_id}/postpone",
            headers=cit_headers,
            json={"reason": f"Postpone #{idx}"},
        )
        assert r_p.status_code == 200, r_p.text
        assert r_p.json()["postpone_count"] == idx
        assert r_p.json()["status"] == "REQUESTED"
        assert client.get(f"/api/v1/requests/{req_id}", headers=cit_headers).json()["status"] == "INTERACTION_REQUIRED"

    # Staff allots 4th slot
    assert (
        client.post(
            f"/api/v1/requests/{req_id}/interactions/allot-slot",
            headers=emp_a_headers,
            json={
                "interaction_id": int_id,
                "slot_date": work_day,
                "start_time": "14:00:00",
                "attending_staff_id": ctx["emp_a_id"],
            },
        ).status_code
        == 200
    )

    # 4th postponement is blocked with 409
    assert (
        client.post(
            f"/api/v1/requests/{req_id}/interactions/{int_id}/postpone",
            headers=cit_headers,
            json={"reason": "Postpone #4"},
        ).status_code
        == 409
    )

    # Staff marks MISSED -> increments postpone_count to 4 and notifies Manager
    r_missed = client.post(
        f"/api/v1/requests/{req_id}/interactions/{int_id}/outcome",
        headers=emp_a_headers,
        json={"outcome": "MISSED", "note": "No show"},
    )
    assert r_missed.status_code == 200
    assert r_missed.json()["postpone_count"] == 4

    # Manager reschedules missed visit
    r_resched = client.post(
        f"/api/v1/requests/{req_id}/interactions/{int_id}/manager-decision",
        headers=cadmin_a_headers,
        json={
            "decision": "RESCHEDULE",
            "slot_date": work_day,
            "start_time": "15:00:00",
            "attending_staff_id": ctx["emp_a_id"],
            "reason": "Final manager allotment",
        },
    )
    assert r_resched.status_code == 200, r_resched.text
    assert r_resched.json()["status"] == "SCHEDULED"


def test_missed_counts_as_postponement_and_manager_cancel_refund(
    client: TestClient, db_session: Session
) -> None:
    ctx = _setup_visit_slot_scenario(db_session)
    cadmin_a_headers = _login(client, ctx["cadmin_a_email"], "Pass123!")
    emp_a_headers = _login(client, ctx["emp_a_email"], "Pass123!")
    cit_headers = _login(client, ctx["citizen_email"], "Pass123!")

    req_id, int_id = _create_interaction_request(
        client,
        cit_headers,
        emp_a_headers,
        str(ctx["centre_a"].id),
        str(ctx["service"].id),
        str(ctx["interaction_req"].id),
    )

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

    work_day = _next_working_day().isoformat()
    assert (
        client.post(
            f"/api/v1/requests/{req_id}/interactions/allot-slot",
            headers=emp_a_headers,
            json={
                "interaction_id": int_id,
                "slot_date": work_day,
                "start_time": "10:00:00",
                "attending_staff_id": ctx["emp_a_id"],
            },
        ).status_code
        == 200
    )

    # Missed without postponement counts as 1 postponement
    r_missed = client.post(
        f"/api/v1/requests/{req_id}/interactions/{int_id}/outcome",
        headers=emp_a_headers,
        json={"outcome": "MISSED", "note": "No show"},
    )
    assert r_missed.status_code == 200
    assert r_missed.json()["postpone_count"] == 1

    # Manager cancels -> 6.4 refund created
    r_cancel = client.post(
        f"/api/v1/requests/{req_id}/interactions/{int_id}/manager-decision",
        headers=cadmin_a_headers,
        json={"decision": "CANCEL", "reason": "Citizen unreachable"},
    )
    assert r_cancel.status_code == 200, r_cancel.text
    assert r_cancel.json()["status"] == "CANCELLED"

    payments = db_session.scalars(
        select(RequestPayment).where(RequestPayment.request_id == UUID(req_id))
    ).all()
    refunds = [p for p in payments if p.provider == "refund"]
    assert len(refunds) == 1
    meta = json.loads(refunds[0].components_json or "{}")
    assert meta["stage_reached"] == 3
    assert meta["refund_amount"] == "100.00"
