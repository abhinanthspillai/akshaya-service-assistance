from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.api import api_router
from app.core.config import get_settings
from app.core.database import get_db
from app.core.logging import configure_logging


class HealthResponse(BaseModel):
    status: str


_DETAIL_TO_ERROR_CODE: dict[str, str] = {
    "incorrect email or password": "AUTH_INVALID_CREDENTIALS",
    "inactive user": "AUTH_INACTIVE_USER",
    "employee at maximum capacity": "EMP_MAX_CAPACITY",
    "target employee is at maximum capacity": "EMP_MAX_CAPACITY",
    "postponement limit reached": "VISIT_POSTPONE_LIMIT",
    "tracking code not found": "TRACKING_NOT_FOUND",
    "verification code not found": "VERIFY_NOT_FOUND",
    "email already registered": "EMAIL_ALREADY_REGISTERED",
}

_STATUS_TO_ERROR_CODE: dict[int, str] = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    409: "CONFLICT",
    422: "VALIDATION_ERROR",
    429: "RATE_LIMITED",
    502: "BAD_GATEWAY",
}


def _resolve_error_code(status_code: int, detail: object) -> str:
    if isinstance(detail, str):
        norm = detail.strip().lower().rstrip(".")
        if norm in _DETAIL_TO_ERROR_CODE:
            return _DETAIL_TO_ERROR_CODE[norm]
        for pattern, code in _DETAIL_TO_ERROR_CODE.items():
            if pattern in norm:
                return code
    return _STATUS_TO_ERROR_CODE.get(status_code, "INTERNAL_ERROR" if status_code >= 500 else "REQUEST_ERROR")


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings)

    app = FastAPI(title="Akshaya Service Assistance API")

    # Configure CORS middleware
    origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
    if "*" in origins:
        origins = ["*"]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins if origins else ["*"],
        allow_origin_regex=r"^https:\/\/.*\.netlify\.app$"
        if any("netlify.app" in o for o in origins)
        else None,
        allow_credentials=True if "*" not in origins else False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api/v1")

    # Serve avatars as static files
    settings = get_settings()
    avatars_dir = Path(settings.file_storage_path) / "avatars"
    avatars_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/api/v1/avatars", StaticFiles(directory=str(avatars_dir)), name="avatars")

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": exc.detail,
                "error_code": _resolve_error_code(exc.status_code, exc.detail),
            },
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "detail": jsonable_encoder(exc.errors()),
                "error_code": "VALIDATION_ERROR",
            },
        )

    @app.get("/health", response_model=HealthResponse)
    @app.get("/api/health", response_model=HealthResponse)
    def health(db: Session = Depends(get_db)) -> HealthResponse:
        db.execute(text("SELECT 1"))
        return HealthResponse(status="ok")

    return app


app = create_app()
