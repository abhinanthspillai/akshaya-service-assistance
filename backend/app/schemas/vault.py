from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class FamilyMemberCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=160)
    relationship: str = Field(..., min_length=2, max_length=60)
    date_of_birth: date | None = None
    gender: str | None = Field(default=None, max_length=32)
    id_number_masked: str | None = Field(default=None, max_length=64)


class FamilyMemberUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)
    relationship: str | None = Field(default=None, min_length=2, max_length=60)
    date_of_birth: date | None = None
    gender: str | None = Field(default=None, max_length=32)
    id_number_masked: str | None = Field(default=None, max_length=64)


class FamilyMemberResponse(BaseModel):
    id: UUID
    user_id: UUID
    full_name: str
    relationship: str
    date_of_birth: date | None
    gender: str | None
    id_number_masked: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VaultDocumentResponse(BaseModel):
    id: UUID
    user_id: UUID
    family_member_id: UUID | None
    document_type: str
    original_filename: str
    content_type: str
    size_bytes: int
    sha256: str
    expiry_date: date | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VaultListResponse(BaseModel):
    used_bytes: int
    quota_bytes: int
    items: list[VaultDocumentResponse]


class AttachFromVaultRequest(BaseModel):
    requirement_id: UUID
    vault_document_id: UUID
