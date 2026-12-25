from datetime import date
from hashlib import sha256
from pathlib import Path, PurePath
from typing import Annotated, Any
from uuid import UUID, uuid4

from fastapi import APIRouter, File, Form, HTTPException, Query, Response, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import func, select

from app.api.deps import CurrentUserCitizen, SessionDep
from app.core.config import get_settings
from app.models.vault import FamilyMember, VaultDocument
from app.schemas.vault import (
    FamilyMemberCreate,
    FamilyMemberResponse,
    FamilyMemberUpdate,
    VaultDocumentResponse,
    VaultListResponse,
)

family_router = APIRouter()
vault_router = APIRouter()

_ALLOWED_EXTENSIONS_BY_MIME: dict[str, set[str]] = {
    "application/pdf": {".pdf"},
    "image/jpeg": {".jpg", ".jpeg"},
    "image/png": {".png"},
    "image/webp": {".webp"},
}


def _vault_file_path(storage_key: str) -> Path:
    root = Path(get_settings().file_storage_path).resolve()
    target = (root / storage_key).resolve()
    if root not in target.parents:
        raise HTTPException(status_code=400, detail="Invalid storage key")
    return target


@family_router.get("/", response_model=list[FamilyMemberResponse])
def list_family_members(
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> Any:
    return session.scalars(
        select(FamilyMember)
        .where(FamilyMember.user_id == current_user.id)
        .order_by(FamilyMember.created_at.asc())
    ).all()


@family_router.post(
    "/", response_model=FamilyMemberResponse, status_code=status.HTTP_201_CREATED
)
def create_family_member(
    *,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    body: FamilyMemberCreate,
) -> Any:
    member = FamilyMember(
        user_id=current_user.id,
        full_name=body.full_name.strip(),
        relationship=body.relationship.strip(),
        date_of_birth=body.date_of_birth,
        gender=body.gender,
        id_number_masked=body.id_number_masked,
    )
    session.add(member)
    session.commit()
    session.refresh(member)
    return member


@family_router.patch("/{member_id}", response_model=FamilyMemberResponse)
def update_family_member(
    *,
    member_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    body: FamilyMemberUpdate,
) -> Any:
    member = session.get(FamilyMember, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Family member not found")
    if member.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(member, field, value)
    session.add(member)
    session.commit()
    session.refresh(member)
    return member


@family_router.delete(
    "/{member_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response
)
def delete_family_member(
    *,
    member_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> None:
    member = session.get(FamilyMember, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Family member not found")
    if member.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    session.delete(member)
    session.commit()
    return None


@vault_router.get("/documents", response_model=VaultListResponse)
def list_vault_documents(
    session: SessionDep,
    current_user: CurrentUserCitizen,
    family_member_id: UUID | None = Query(default=None),
) -> Any:
    stmt = select(VaultDocument).where(VaultDocument.user_id == current_user.id)
    if family_member_id is not None:
        stmt = stmt.where(VaultDocument.family_member_id == family_member_id)
    items = session.scalars(stmt.order_by(VaultDocument.created_at.desc())).all()

    used_bytes = (
        session.scalar(
            select(func.coalesce(func.sum(VaultDocument.size_bytes), 0)).where(
                VaultDocument.user_id == current_user.id
            )
        )
        or 0
    )
    return VaultListResponse(
        used_bytes=int(used_bytes),
        quota_bytes=get_settings().vault_quota_bytes,
        items=list(items),
    )


@vault_router.post(
    "/documents",
    response_model=VaultDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_vault_document(
    *,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    document_type: Annotated[str, Form()],
    family_member_id: Annotated[UUID | None, Form()] = None,
    expiry_date: Annotated[date | None, Form()] = None,
    file: Annotated[UploadFile, File()],
) -> Any:
    if family_member_id is not None:
        member = session.get(FamilyMember, family_member_id)
        if not member:
            raise HTTPException(status_code=404, detail="Family member not found")
        if member.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")

    content_type = file.content_type or "application/octet-stream"
    allowed_extensions = _ALLOWED_EXTENSIONS_BY_MIME.get(content_type)
    if not allowed_extensions:
        raise HTTPException(status_code=422, detail="Unsupported file type")

    original_filename = PurePath(file.filename or "upload").name[:255] or "upload"
    suffix = Path(original_filename).suffix.lower()
    if suffix not in allowed_extensions:
        raise HTTPException(status_code=422, detail="File extension does not match content type")

    try:
        data = await file.read()
    finally:
        await file.close()

    size = len(data)
    settings = get_settings()
    if size == 0:
        raise HTTPException(status_code=422, detail="Uploaded file must not be empty")
    if size > settings.max_upload_size_bytes:
        raise HTTPException(status_code=413, detail="Uploaded file exceeds allowed size")

    used_bytes = (
        session.scalar(
            select(func.coalesce(func.sum(VaultDocument.size_bytes), 0)).where(
                VaultDocument.user_id == current_user.id
            )
        )
        or 0
    )
    if int(used_bytes) + size > settings.vault_quota_bytes:
        raise HTTPException(status_code=413, detail="Vault storage quota exceeded")

    storage_key = f"vault/{current_user.id}/{uuid4()}_{original_filename}"
    dest = _vault_file_path(storage_key)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)

    doc = VaultDocument(
        user_id=current_user.id,
        family_member_id=family_member_id,
        document_type=document_type.strip(),
        storage_key=storage_key,
        original_filename=original_filename,
        content_type=content_type,
        size_bytes=size,
        sha256=sha256(data).hexdigest(),
        expiry_date=expiry_date,
    )
    session.add(doc)
    session.commit()
    session.refresh(doc)
    return doc


@vault_router.get("/documents/{doc_id}/download")
def download_vault_document(
    *,
    doc_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> Any:
    doc = session.get(VaultDocument, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Vault document not found")
    if doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    file_path = _vault_file_path(doc.storage_key)
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found in storage")
    return FileResponse(path=file_path, media_type=doc.content_type, filename=doc.original_filename)


@vault_router.delete(
    "/documents/{doc_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response
)
def delete_vault_document(
    *,
    doc_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> None:
    doc = session.get(VaultDocument, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Vault document not found")
    if doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    file_path = _vault_file_path(doc.storage_key)
    if file_path.is_file():
        file_path.unlink()

    session.delete(doc)
    session.commit()
    return None
