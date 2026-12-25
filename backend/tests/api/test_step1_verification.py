from io import BytesIO
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.centre import AkshayaCentre
from app.models.document import RequestDocument
from app.models.interaction import RequestInteraction
from app.models.request import ServiceRequest
from app.models.service import (
    Service,
    ServiceDocumentRequirement,
    ServiceRequirementAllowedFileType,
)


@pytest.fixture
def second_centre(db_session: Session) -> AkshayaCentre:
    c = AkshayaCentre(
        id=uuid4(),
        name="Centre B",
        code="CB002",
        address_text="Address B",
        district="Kottayam",
        is_active=True,
    )
    db_session.add(c)
    db_session.commit()
    return c


@pytest.fixture
def centre_b_request(
    db_session: Session, normal_user_id: str, second_centre: AkshayaCentre
) -> ServiceRequest:
    service = Service(
        id=uuid4(),
        name="Service B",
        code=f"SB_{uuid4().hex[:6]}",
        service_type="B",
        base_fee=50,
        is_active=True,
    )
    db_session.add(service)
    db_session.commit()

    req = ServiceRequest(
        id=uuid4(),
        citizen_id=UUID(normal_user_id),
        service_id=service.id,
        selected_centre_id=second_centre.id,
        status="UNDER_REVIEW",
        service_type_snapshot="B",
        service_name_snapshot="Service B",
        fee_snapshot=50,
    )
    db_session.add(req)
    db_session.commit()
    return req


# --- 1. Parametrised cross-centre 403/404 over every action endpoint ---


@pytest.mark.parametrize(
    "endpoint_suffix,payload",
    [
        ("accept", {}),
        ("accept-and-start-review", {}),
        ("start-review", {}),
        ("mark-ready", {}),
        ("mark-ready-and-start-processing", {}),
        ("documents/approve-all", {}),
        ("start-processing", {}),
        ("unable-to-proceed", {"reason": "Not eligible"}),
        ("request-payment", {}),
        ("complete", {"collection_instructions": "Come pick up"}),
        ("reassign", {"employee_id": str(uuid4())}),
        ("require-interaction", {"requirement_id": str(uuid4()), "reason": "Meet in person"}),
        (
            "schedule-interaction",
            {"interaction_id": str(uuid4()), "scheduled_at": "2026-09-30T10:00:00Z"},
        ),
        ("messages", {"body": "Cross centre message attempt"}),
    ],
)
def test_cross_centre_action_endpoints_forbidden(
    client: TestClient,
    employee_headers: dict[str, str],
    centre_b_request: ServiceRequest,
    endpoint_suffix: str,
    payload: dict,
):
    r = client.post(
        f"/api/v1/requests/{centre_b_request.id}/{endpoint_suffix}",
        headers=employee_headers,
        json=payload,
    )
    assert r.status_code in (403, 404), (
        f"Expected 403 or 404 for {endpoint_suffix}, got {r.status_code}: {r.text}"
    )


@pytest.mark.parametrize(
    "endpoint_suffix",
    [
        "documents",
        "document-reviews",
        "interactions",
        "messages",
        "payments",
        "history",
        "citizen",
        "",
    ],
)
def test_cross_centre_read_endpoints_forbidden(
    client: TestClient,
    employee_headers: dict[str, str],
    centre_b_request: ServiceRequest,
    endpoint_suffix: str,
):
    url = f"/api/v1/requests/{centre_b_request.id}/{endpoint_suffix}".rstrip("/")
    r = client.get(url, headers=employee_headers)
    assert r.status_code == 403, f"Expected 403 for GET {url}, got {r.status_code}: {r.text}"


def test_cross_centre_document_download_forbidden(
    client: TestClient,
    db_session: Session,
    employee_headers: dict[str, str],
    centre_b_request: ServiceRequest,
    normal_user_id: str,
):
    doc = RequestDocument(
        id=uuid4(),
        request_id=centre_b_request.id,
        requirement_id=uuid4(),
        storage_key="request-documents/fake.pdf",
        original_filename="fake.pdf",
        content_type="application/pdf",
        size_bytes=100,
        sha256="fakehash",
        status="SUBMITTED",
        is_current=True,
        uploaded_by_id=UUID(normal_user_id),
    )
    db_session.add(doc)
    db_session.commit()

    r = client.get(
        f"/api/v1/requests/{centre_b_request.id}/documents/{doc.id}/download",
        headers=employee_headers,
    )
    assert r.status_code == 403, f"Expected 403 for download, got {r.status_code}: {r.text}"


EXPLICIT_REQUEST_ROUTE_ALLOWLIST = {
    (
        "DELETE",
        "/api/v1/requests/{request_id}",
    ): "Citizen draft deletion route; restricted to draft owner citizen.",
    (
        "POST",
        "/api/v1/requests/{request_id}/select-centre",
    ): "Citizen pre-submission routing to choose target Akshaya centre.",
    (
        "POST",
        "/api/v1/requests/{request_id}/submit",
    ): "Citizen submission action to submit request to selected centre.",
    (
        "POST",
        "/api/v1/requests/{request_id}/pre-validate",
    ): "Citizen pre-validation check against required service documents.",
    (
        "POST",
        "/api/v1/requests/{request_id}/cancel",
    ): "Citizen-initiated request cancellation; owner-restricted.",
    (
        "POST",
        "/api/v1/requests/{request_id}/close",
    ): "Citizen terminal closure after request completion.",
    (
        "POST",
        "/api/v1/requests/{request_id}/documents",
    ): "Citizen document upload endpoint for requirement submissions and re-uploads.",
    (
        "POST",
        "/api/v1/requests/{request_id}/payments/{payment_id}/confirm",
    ): "Citizen mock payment confirmation gateway endpoint.",
    (
        "POST",
        "/api/v1/requests/{request_id}/payments/{payment_id}/fail",
    ): "Citizen mock payment failure callback endpoint.",
    (
        "POST",
        "/api/v1/requests/{request_id}/payments/{payment_id}/cancel",
    ): "Citizen mock payment cancellation endpoint.",
    (
        "GET",
        "/api/v1/requests/{request_id}/output",
    ): "Citizen output delivery endpoint to download generated certificate/document.",
    (
        "POST",
        "/api/v1/requests/{request_id}/payments/{payment_id}/razorpay-order",
    ): "Citizen endpoint to generate Razorpay order for pending service fee.",
    (
        "POST",
        "/api/v1/requests/{request_id}/payments/{payment_id}/razorpay-verify",
    ): "Citizen endpoint to verify Razorpay payment signature.",
    (
        "GET",
        "/api/v1/conversations/request/{request_id}",
    ): "Participant route to fetch chat conversation thread for a service request.",
    (
        "GET",
        "/api/v1/requests/{request_id}/otp",
    ): "Participant route to check active OTP relay state for request.",
    (
        "POST",
        "/api/v1/requests/{request_id}/otp/request",
    ): "Staff route to request relay OTP from citizen during government portal processing.",
    (
        "POST",
        "/api/v1/requests/{request_id}/otp/submit",
    ): "Citizen route to submit government portal OTP code.",
    (
        "POST",
        "/api/v1/requests/{request_id}/otp/resolve",
    ): "Staff route to resolve/mark relayed OTP as consumed or expired.",
    (
        "POST",
        "/api/v1/requests/{request_id}/interactions/allot-slot",
    ): "Centre staff/administrator same-centre endpoint to allot a 1-to-1 visit slot.",
    (
        "POST",
        "/api/v1/requests/{request_id}/interactions/{interaction_id}/postpone",
    ): "Citizen owner-only endpoint to postpone a scheduled centre visit slot (blocked after 3rd postponement).",
    (
        "POST",
        "/api/v1/requests/{request_id}/interactions/{interaction_id}/manager-decision",
    ): "Centre Administrator same-centre endpoint to reschedule or cancel after a missed visit.",
    (
        "POST",
        "/api/v1/requests/{request_id}/documents/attach-from-vault",
    ): "Citizen owner-only endpoint to copy a private vault document into a service request.",
    (
        "POST",
        "/api/v1/requests/{request_id}/output/certificate",
    ): "Assigned staff endpoint to upload completed certificate and generate verification code.",
    (
        "GET",
        "/api/v1/requests/{request_id}/output/certificate",
    ): "Authorized participant endpoint to download the completed certificate file.",
    (
        "POST",
        "/api/v1/requests/{request_id}/rating",
    ): "Citizen owner-only endpoint to submit one rating per completed/closed request.",
    (
        "GET",
        "/api/v1/requests/{request_id}/rating",
    ): "Authorized participant endpoint to view the rating for a request.",
}

CROSS_CENTRE_COVERED_ROUTES = {
    # Action endpoints tested in test_cross_centre_action_endpoints_forbidden
    ("POST", "/api/v1/requests/{request_id}/accept"),
    ("POST", "/api/v1/requests/{request_id}/accept-and-start-review"),
    ("POST", "/api/v1/requests/{request_id}/start-review"),
    ("POST", "/api/v1/requests/{request_id}/mark-ready"),
    ("POST", "/api/v1/requests/{request_id}/mark-ready-and-start-processing"),
    ("POST", "/api/v1/requests/{request_id}/documents/approve-all"),
    ("POST", "/api/v1/requests/{request_id}/start-processing"),
    ("POST", "/api/v1/requests/{request_id}/unable-to-proceed"),
    ("POST", "/api/v1/requests/{request_id}/request-payment"),
    ("POST", "/api/v1/requests/{request_id}/complete"),
    ("POST", "/api/v1/requests/{request_id}/reassign"),
    ("POST", "/api/v1/requests/{request_id}/require-interaction"),
    ("POST", "/api/v1/requests/{request_id}/schedule-interaction"),
    ("POST", "/api/v1/requests/{request_id}/messages"),
    # Sub-resource action endpoints tested in dedicated tests
    ("POST", "/api/v1/requests/{request_id}/documents/{document_id}/review"),
    ("POST", "/api/v1/requests/{request_id}/interactions/{interaction_id}/outcome"),
    # Read endpoints tested in test_cross_centre_read_endpoints_forbidden
    ("GET", "/api/v1/requests/{request_id}"),
    ("GET", "/api/v1/requests/{request_id}/documents"),
    ("GET", "/api/v1/requests/{request_id}/documents/{document_id}/download"),
    ("GET", "/api/v1/requests/{request_id}/document-reviews"),
    ("GET", "/api/v1/requests/{request_id}/interactions"),
    ("GET", "/api/v1/requests/{request_id}/messages"),
    ("GET", "/api/v1/requests/{request_id}/payments"),
    ("GET", "/api/v1/requests/{request_id}/history"),
    ("GET", "/api/v1/requests/{request_id}/citizen"),
}


def test_all_request_scoped_routes_are_covered_or_allowlisted():
    from app.main import app

    openapi_paths = app.openapi()["paths"]
    all_request_routes = set()

    for path, methods in openapi_paths.items():
        if "{request_id}" in path:
            for method in methods.keys():
                if method.upper() in ("GET", "POST", "PUT", "PATCH", "DELETE"):
                    all_request_routes.add((method.upper(), path))

    unaccounted = []
    for route in all_request_routes:
        if (
            route not in CROSS_CENTRE_COVERED_ROUTES
            and route not in EXPLICIT_REQUEST_ROUTE_ALLOWLIST
        ):
            unaccounted.append(f"{route[0]} {route[1]}")

    assert not unaccounted, (
        "The following request-scoped routes are neither covered by cross-centre tests "
        "nor present on the explicit allowlist with a written reason:\n" + "\n".join(unaccounted)
    )

    for route, reason in EXPLICIT_REQUEST_ROUTE_ALLOWLIST.items():
        assert reason and len(reason.strip()) > 10, (
            f"Allowlisted route {route} must have a written reason."
        )


def test_cross_centre_document_review_forbidden(
    client: TestClient,
    db_session: Session,
    employee_headers: dict[str, str],
    centre_b_request: ServiceRequest,
    normal_user_id: str,
):
    doc = RequestDocument(
        id=uuid4(),
        request_id=centre_b_request.id,
        requirement_id=uuid4(),
        storage_key="request-documents/fake.pdf",
        original_filename="fake.pdf",
        content_type="application/pdf",
        size_bytes=100,
        sha256="fakehash",
        status="SUBMITTED",
        is_current=True,
        uploaded_by_id=UUID(normal_user_id),
    )
    db_session.add(doc)
    db_session.commit()

    r = client.post(
        f"/api/v1/requests/{centre_b_request.id}/documents/{doc.id}/review",
        headers=employee_headers,
        json={"decision": "APPROVED"},
    )
    assert r.status_code in (403, 404)


def test_cross_centre_interaction_outcome_forbidden(
    client: TestClient,
    db_session: Session,
    employee_headers: dict[str, str],
    centre_b_request: ServiceRequest,
    normal_user_id: str,
):
    interaction = RequestInteraction(
        id=uuid4(),
        request_id=centre_b_request.id,
        requirement_id=uuid4(),
        requested_by_id=UUID(normal_user_id),
        status="SCHEDULED",
        reason="Test",
    )
    db_session.add(interaction)
    db_session.commit()

    r = client.post(
        f"/api/v1/requests/{centre_b_request.id}/interactions/{interaction.id}/outcome",
        headers=employee_headers,
        json={"outcome": "COMPLETED", "note": "Finished"},
    )
    assert r.status_code in (403, 404)


# --- 2. Partial vs full document replacement ---


def test_partial_vs_full_document_replacement(
    client: TestClient,
    db_session: Session,
    normal_user_headers: dict[str, str],
    normal_user_id: str,
    test_centre_id: str,
):
    service = Service(
        id=uuid4(),
        name="Multi-Doc Service",
        code=f"MD_{uuid4().hex[:6]}",
        service_type="A",
        base_fee=10,
        is_active=True,
    )
    db_session.add(service)

    req1 = ServiceDocumentRequirement(
        id=uuid4(), service_id=service.id, name="Doc 1", requirement_type="REQUIRED"
    )
    req2 = ServiceDocumentRequirement(
        id=uuid4(), service_id=service.id, name="Doc 2", requirement_type="REQUIRED"
    )
    ft1 = ServiceRequirementAllowedFileType(requirement_id=req1.id, mime_type="application/pdf")
    ft2 = ServiceRequirementAllowedFileType(requirement_id=req2.id, mime_type="application/pdf")
    db_session.add_all([req1, req2, ft1, ft2])
    db_session.commit()

    # Create service request in CORRECTION_REQUIRED with two documents requiring replacement
    sreq = ServiceRequest(
        id=uuid4(),
        citizen_id=UUID(normal_user_id),
        service_id=service.id,
        selected_centre_id=UUID(test_centre_id),
        status="CORRECTION_REQUIRED",
        service_type_snapshot="A",
        service_name_snapshot="Multi-Doc Service",
    )
    db_session.add(sreq)

    doc1 = RequestDocument(
        id=uuid4(),
        request_id=sreq.id,
        requirement_id=req1.id,
        storage_key="fake/path1.pdf",
        original_filename="doc1.pdf",
        content_type="application/pdf",
        size_bytes=100,
        sha256="h1",
        status="REUPLOAD_REQUIRED",
        is_current=True,
        uploaded_by_id=UUID(normal_user_id),
    )
    doc2 = RequestDocument(
        id=uuid4(),
        request_id=sreq.id,
        requirement_id=req2.id,
        storage_key="fake/path2.pdf",
        original_filename="doc2.pdf",
        content_type="application/pdf",
        size_bytes=100,
        sha256="h2",
        status="REUPLOAD_REQUIRED",
        is_current=True,
        uploaded_by_id=UUID(normal_user_id),
    )
    db_session.add_all([doc1, doc2])
    db_session.commit()

    # Step A: Upload replacement for doc1 ONLY (partial replacement)
    file_bytes1 = BytesIO(b"%PDF-1.4 replacement content 1")
    r1 = client.post(
        f"/api/v1/requests/{sreq.id}/documents",
        headers=normal_user_headers,
        data={"requirement_id": str(req1.id)},
        files={"file": ("doc1_v2.pdf", file_bytes1, "application/pdf")},
    )
    assert r1.status_code == 201, r1.text

    db_session.refresh(sreq)
    # MUST REMAIN in CORRECTION_REQUIRED because doc2 is still REUPLOAD_REQUIRED
    assert sreq.status == "CORRECTION_REQUIRED"

    # Step B: Upload replacement for doc2 (full replacement)
    file_bytes2 = BytesIO(b"%PDF-1.4 replacement content 2")
    r2 = client.post(
        f"/api/v1/requests/{sreq.id}/documents",
        headers=normal_user_headers,
        data={"requirement_id": str(req2.id)},
        files={"file": ("doc2_v2.pdf", file_bytes2, "application/pdf")},
    )
    assert r2.status_code == 201, r2.text

    db_session.refresh(sreq)
    # MUST transition to UNDER_REVIEW now that all replacements are uploaded
    assert sreq.status == "UNDER_REVIEW"


# --- 3. Centre-first search ---


def test_centre_first_search(
    client: TestClient,
    db_session: Session,
    employee_headers: dict[str, str],
    test_centre_id: str,
    second_centre: AkshayaCentre,
    normal_user_id: str,
):
    service = Service(
        id=uuid4(),
        name="Income Certificate",
        code=f"IC_{uuid4().hex[:6]}",
        service_type="A",
        base_fee=25,
        is_active=True,
    )
    db_session.add(service)
    db_session.commit()

    # Request at Employee's centre
    req_a = ServiceRequest(
        id=uuid4(),
        citizen_id=UUID(normal_user_id),
        service_id=service.id,
        selected_centre_id=UUID(test_centre_id),
        status="UNDER_REVIEW",
        service_type_snapshot="A",
        service_name_snapshot="Income Certificate",
    )
    # Request at other centre
    req_b = ServiceRequest(
        id=uuid4(),
        citizen_id=UUID(normal_user_id),
        service_id=service.id,
        selected_centre_id=second_centre.id,
        status="UNDER_REVIEW",
        service_type_snapshot="A",
        service_name_snapshot="Income Certificate",
    )
    db_session.add_all([req_a, req_b])
    db_session.commit()

    # Employee searches for "Income"
    r = client.get("/api/v1/requests/", headers=employee_headers, params={"q": "Income"})
    assert r.status_code == 200
    data = r.json()
    returned_ids = [item["id"] for item in data["items"]]
    assert str(req_a.id) in returned_ids
    assert str(req_b.id) not in returned_ids

    # Employee searches for Centre B request's short ID
    short_id_b = f"#{str(req_b.id)[:8]}"
    r2 = client.get("/api/v1/requests/", headers=employee_headers, params={"q": short_id_b})
    assert r2.status_code == 200
    assert len(r2.json()["items"]) == 0


# --- 4. Search % and _ escaping ---


def test_search_escaping_wildcards_and_short_id(
    client: TestClient,
    db_session: Session,
    employee_headers: dict[str, str],
    test_centre_id: str,
    normal_user_id: str,
):
    service = Service(
        id=uuid4(),
        name="Wildcard Service",
        code=f"WS_{uuid4().hex[:6]}",
        service_type="A",
        base_fee=10,
        is_active=True,
    )
    db_session.add(service)

    # req1 has literal % and _
    req1 = ServiceRequest(
        id=uuid4(),
        citizen_id=UUID(normal_user_id),
        service_id=service.id,
        selected_centre_id=UUID(test_centre_id),
        status="ACCEPTED",
        service_type_snapshot="A",
        service_name_snapshot="Special_50%_Service",
    )
    # req2 has standard characters
    req2 = ServiceRequest(
        id=uuid4(),
        citizen_id=UUID(normal_user_id),
        service_id=service.id,
        selected_centre_id=UUID(test_centre_id),
        status="ACCEPTED",
        service_type_snapshot="A",
        service_name_snapshot="Standard Service",
    )
    db_session.add_all([req1, req2])
    db_session.commit()

    # Search for % should only match req1
    r_pct = client.get("/api/v1/requests/", headers=employee_headers, params={"q": "%"})
    assert r_pct.status_code == 200
    pct_ids = [item["id"] for item in r_pct.json()["items"]]
    assert str(req1.id) in pct_ids
    assert str(req2.id) not in pct_ids

    # Search for _ should only match req1
    r_und = client.get("/api/v1/requests/", headers=employee_headers, params={"q": "_"})
    assert r_und.status_code == 200
    und_ids = [item["id"] for item in r_und.json()["items"]]
    assert str(req1.id) in und_ids
    assert str(req2.id) not in und_ids

    # Search for short ID prefix (#xxxxxxxx) of req2
    short_id = f"#{str(req2.id)[:8]}"
    r_id = client.get("/api/v1/requests/", headers=employee_headers, params={"q": short_id})
    assert r_id.status_code == 200
    id_results = [item["id"] for item in r_id.json()["items"]]
    assert str(req2.id) in id_results
    assert str(req1.id) not in id_results
