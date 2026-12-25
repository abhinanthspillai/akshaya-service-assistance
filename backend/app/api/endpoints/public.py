from collections import defaultdict, deque
from datetime import datetime
from io import BytesIO
from threading import Lock
import time
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request, Response
from pydantic import BaseModel
import segno
from sqlalchemy import select

from app.api.deps import SessionDep
from app.models.request import ServiceRequest
from app.models.verification import CertificateVerification

router = APIRouter()

_RATE_LOCK = Lock()
_RATE_BUCKETS: dict[str, deque[float]] = defaultdict(deque)
RATE_LIMIT_MAX_REQUESTS = 30
RATE_LIMIT_WINDOW_SECONDS = 60


def reset_public_rate_limiter() -> None:
    with _RATE_LOCK:
        _RATE_BUCKETS.clear()


def _enforce_rate_limit(request: Request) -> None:
    forwarded = request.headers.get("x-forwarded-for")
    client_ip = (
        forwarded.split(",")[0].strip()
        if forwarded
        else (request.client.host if request.client else "unknown")
    )
    now = time.monotonic()
    with _RATE_LOCK:
        q = _RATE_BUCKETS[client_ip]
        while q and (now - q[0]) > RATE_LIMIT_WINDOW_SECONDS:
            q.popleft()
        if len(q) >= RATE_LIMIT_MAX_REQUESTS:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
            )
        q.append(now)


class PublicTrackResponse(BaseModel):
    tracking_code: str
    service_name: str
    status: str
    submitted_at: datetime | None
    updated_at: datetime
    completed_at: datetime | None


class PublicVerifyResponse(BaseModel):
    verified: bool
    verification_code: str
    file_sha256: str
    hash_match: bool | None = None
    service_name: str
    issued_at: datetime
    disclaimer: str


@router.get("/track/{tracking_code}", response_model=PublicTrackResponse)
def public_track_request(
    tracking_code: str,
    request: Request,
    session: SessionDep,
) -> Any:
    _enforce_rate_limit(request)
    service_request = session.scalar(
        select(ServiceRequest).where(ServiceRequest.tracking_code == tracking_code.strip())
    )
    if not service_request:
        raise HTTPException(status_code=404, detail="Tracking code not found")
    return PublicTrackResponse(
        tracking_code=service_request.tracking_code or tracking_code,
        service_name=service_request.service_name_snapshot,
        status=service_request.status,
        submitted_at=service_request.submitted_at,
        updated_at=service_request.updated_at,
        completed_at=service_request.completed_at,
    )


@router.get("/verify/{verification_code}", response_model=PublicVerifyResponse)
def public_verify_certificate(
    verification_code: str,
    request: Request,
    session: SessionDep,
    file_sha256: str | None = Query(default=None),
) -> Any:
    _enforce_rate_limit(request)
    record = session.scalar(
        select(CertificateVerification).where(
            CertificateVerification.verification_code == verification_code.strip()
        )
    )
    if not record:
        raise HTTPException(status_code=404, detail="Verification record not found")

    service_request = session.get(ServiceRequest, record.request_id)
    hash_match: bool | None = None
    if file_sha256 is not None:
        hash_match = file_sha256.strip().lower() == record.file_sha256.lower()

    return PublicVerifyResponse(
        verified=True,
        verification_code=record.verification_code,
        file_sha256=record.file_sha256,
        hash_match=hash_match,
        service_name=service_request.service_name_snapshot if service_request else "Service",
        issued_at=record.issued_at,
        disclaimer="This confirms the file was issued through SAHAYA and does not replace official government verification.",
    )


@router.get("/verify/{verification_code}/qr")
def public_verify_qr(
    verification_code: str,
    request: Request,
    session: SessionDep,
) -> Response:
    _enforce_rate_limit(request)
    record = session.scalar(
        select(CertificateVerification).where(
            CertificateVerification.verification_code == verification_code.strip()
        )
    )
    if not record:
        raise HTTPException(status_code=404, detail="Verification record not found")

    qr = segno.make(f"/verify/{record.verification_code}")
    buf = BytesIO()
    qr.save(buf, kind="svg", scale=4, xmldecl=False)
    return Response(content=buf.getvalue(), media_type="image/svg+xml")
