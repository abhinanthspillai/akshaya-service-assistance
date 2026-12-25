from fastapi import APIRouter

from app.api.endpoints import (
    analytics,
    audit,
    auth,
    centres,
    conversations,
    escalations,
    notifications,
    public,
    requests,
    schemes,
    services,
    staff,
    tickets,
    users,
    vault,
)
from app.schemas.otp import PendingCitizenOtpResponse

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(centres.router, prefix="/centres", tags=["centres"])
api_router.include_router(staff.router, tags=["staff administration"])
api_router.include_router(staff.router, prefix="/staff", tags=["staff administration"])
api_router.include_router(services.router, prefix="/services", tags=["services"])

api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
api_router.include_router(requests.router, prefix="/requests", tags=["requests"])
api_router.include_router(escalations.router, prefix="/escalations", tags=["escalations"])
api_router.include_router(tickets.router, prefix="/tickets", tags=["tickets"])
api_router.include_router(audit.router, prefix="/audit", tags=["audit"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(vault.family_router, prefix="/family-members", tags=["family"])
api_router.include_router(vault.vault_router, prefix="/vault", tags=["vault"])
api_router.include_router(schemes.schemes_router, prefix="/schemes", tags=["schemes"])
api_router.include_router(schemes.eligibility_router, prefix="/eligibility", tags=["eligibility"])
api_router.include_router(schemes.admin_schemes_router, prefix="/admin", tags=["admin schemes"])
api_router.include_router(public.router, prefix="/public", tags=["public"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
# Convenience redirect/inclusion for /me/pending-otp as specified in spec
api_router.add_api_route(
    "/me/pending-otp",
    users.get_pending_otp,
    methods=["GET"],
    response_model=PendingCitizenOtpResponse | None,
    tags=["users"],
)
