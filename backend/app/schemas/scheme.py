from datetime import date, datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SchemeCreate(BaseModel):
    title_en: str = Field(..., min_length=2, max_length=200)
    title_ml: str | None = Field(default=None, max_length=200)
    description_en: str = Field(..., min_length=3)
    description_ml: str | None = None
    department: str = Field(..., min_length=2, max_length=120)
    category: str = Field(..., min_length=2, max_length=120)
    official_source_url: str = Field(..., min_length=5, max_length=512)
    last_verified_at: date
    is_active: bool = True
    is_demo: bool = False


class SchemeUpdate(BaseModel):
    title_en: str | None = Field(default=None, min_length=2, max_length=200)
    title_ml: str | None = Field(default=None, max_length=200)
    description_en: str | None = None
    description_ml: str | None = None
    department: str | None = Field(default=None, min_length=2, max_length=120)
    category: str | None = Field(default=None, min_length=2, max_length=120)
    official_source_url: str | None = Field(default=None, min_length=5, max_length=512)
    last_verified_at: date | None = None
    is_active: bool | None = None
    is_demo: bool | None = None


class SchemeResponse(BaseModel):
    id: UUID
    title_en: str
    title_ml: str | None
    description_en: str
    description_ml: str | None
    department: str
    category: str
    official_source_url: str
    last_verified_at: date
    is_active: bool
    is_demo: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EligibilityRuleCreate(BaseModel):
    service_id: UUID | None = None
    scheme_id: UUID | None = None
    question_key: str = Field(..., min_length=1, max_length=80)
    question_text_en: str = Field(..., min_length=2)
    question_text_ml: str | None = None
    answer_type: Literal["BOOLEAN", "NUMBER", "TEXT", "SELECT"] = "BOOLEAN"
    rule_operator: Literal["EQ", "NEQ", "LTE", "GTE", "LT", "GT", "IN"] = "EQ"
    expected_value: str = Field(..., min_length=1, max_length=255)
    is_required: bool = True
    sort_order: int = 0
    is_active: bool = True

    @model_validator(mode="after")
    def validate_target(self) -> "EligibilityRuleCreate":
        if self.service_id is None and self.scheme_id is None:
            raise ValueError("Either service_id or scheme_id must be provided")
        return self


class EligibilityRuleUpdate(BaseModel):
    question_key: str | None = Field(default=None, min_length=1, max_length=80)
    question_text_en: str | None = None
    question_text_ml: str | None = None
    answer_type: Literal["BOOLEAN", "NUMBER", "TEXT", "SELECT"] | None = None
    rule_operator: Literal["EQ", "NEQ", "LTE", "GTE", "LT", "GT", "IN"] | None = None
    expected_value: str | None = None
    is_required: bool | None = None
    sort_order: int | None = None
    is_active: bool | None = None


class EligibilityRuleResponse(BaseModel):
    id: UUID
    service_id: UUID | None
    scheme_id: UUID | None
    question_key: str
    question_text_en: str
    question_text_ml: str | None
    answer_type: str
    rule_operator: str
    expected_value: str
    is_required: bool
    sort_order: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EligibilityCheckRequest(BaseModel):
    service_id: UUID | None = None
    scheme_id: UUID | None = None
    answers: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_target(self) -> "EligibilityCheckRequest":
        if self.service_id is None and self.scheme_id is None:
            raise ValueError("Either service_id or scheme_id must be provided")
        return self


class EligibilityCheckResponse(BaseModel):
    status: Literal["likely_eligible", "likely_not_eligible", "cannot_tell"]
    reasons: list[str]
    guidance_only: bool = True
