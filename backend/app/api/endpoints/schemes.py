from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import or_, select

from app.api.deps import CurrentUserSysAdmin, SessionDep
from app.core.audit import log_audit
from app.models.scheme import EligibilityRule, Scheme
from app.schemas.scheme import (
    EligibilityCheckRequest,
    EligibilityCheckResponse,
    EligibilityRuleCreate,
    EligibilityRuleResponse,
    EligibilityRuleUpdate,
    SchemeCreate,
    SchemeResponse,
    SchemeUpdate,
)

schemes_router = APIRouter()
eligibility_router = APIRouter()
admin_schemes_router = APIRouter()


def _evaluate_rule(rule: EligibilityRule, raw_val: Any) -> tuple[bool, str | None]:
    """Deterministically evaluate a single eligibility rule. Returns (passed, reason_if_failed)."""
    op = rule.rule_operator
    expected = rule.expected_value.strip()

    if rule.answer_type == "BOOLEAN":
        if isinstance(raw_val, bool):
            actual_bool = raw_val
        elif isinstance(raw_val, str):
            actual_bool = raw_val.strip().lower() in {"true", "yes", "1"}
        else:
            actual_bool = bool(raw_val)
        exp_bool = expected.lower() in {"true", "yes", "1"}
        passed = actual_bool == exp_bool if op == "EQ" else actual_bool != exp_bool
        if not passed:
            return False, f"Does not meet requirement: {rule.question_text_en}"
        return True, None

    if rule.answer_type == "NUMBER":
        try:
            actual_num = float(raw_val)
            exp_num = float(expected)
        except (TypeError, ValueError):
            return False, f"Invalid numeric answer for: {rule.question_text_en}"
        ops = {
            "EQ": actual_num == exp_num,
            "NEQ": actual_num != exp_num,
            "LTE": actual_num <= exp_num,
            "GTE": actual_num >= exp_num,
            "LT": actual_num < exp_num,
            "GT": actual_num > exp_num,
        }
        passed = ops.get(op, False)
        if not passed:
            return False, f"Value {actual_num:g} does not satisfy ({op} {exp_num:g}) for: {rule.question_text_en}"
        return True, None

    # TEXT / SELECT
    actual_str = str(raw_val).strip().lower()
    if op == "IN":
        choices = {c.strip().lower() for c in expected.split(",") if c.strip()}
        passed = actual_str in choices
    elif op == "NEQ":
        passed = actual_str != expected.lower()
    else:
        passed = actual_str == expected.lower()

    if not passed:
        return False, f"Does not meet requirement: {rule.question_text_en}"
    return True, None


# --- Public / Citizen Scheme Directory ---


@schemes_router.get("/", response_model=list[SchemeResponse])
def list_schemes(
    session: SessionDep,
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    department: str | None = Query(default=None),
    include_demo: bool = Query(default=False),
) -> Any:
    stmt = select(Scheme).where(Scheme.is_active.is_(True))
    if not include_demo:
        stmt = stmt.where(Scheme.is_demo.is_(False))
    if category:
        stmt = stmt.where(Scheme.category.ilike(category.strip()))
    if department:
        stmt = stmt.where(Scheme.department.ilike(department.strip()))
    if q:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Scheme.title_en.ilike(pattern),
                Scheme.description_en.ilike(pattern),
                Scheme.department.ilike(pattern),
                Scheme.category.ilike(pattern),
            )
        )
    return session.scalars(stmt.order_by(Scheme.title_en.asc())).all()


@schemes_router.get("/{scheme_id}", response_model=SchemeResponse)
def get_scheme(scheme_id: UUID, session: SessionDep) -> Any:
    scheme = session.get(Scheme, scheme_id)
    if not scheme or not scheme.is_active:
        raise HTTPException(status_code=404, detail="Scheme not found")
    return scheme


# --- Public / Citizen Eligibility Checker ---


@eligibility_router.get("/questions", response_model=list[EligibilityRuleResponse])
def get_eligibility_questions(
    session: SessionDep,
    service_id: UUID | None = Query(default=None),
    scheme_id: UUID | None = Query(default=None),
) -> Any:
    if service_id is None and scheme_id is None:
        raise HTTPException(status_code=422, detail="service_id or scheme_id is required")
    stmt = select(EligibilityRule).where(EligibilityRule.is_active.is_(True))
    if service_id is not None:
        stmt = stmt.where(EligibilityRule.service_id == service_id)
    if scheme_id is not None:
        stmt = stmt.where(EligibilityRule.scheme_id == scheme_id)
    return session.scalars(stmt.order_by(EligibilityRule.sort_order.asc())).all()


@eligibility_router.post("/check", response_model=EligibilityCheckResponse)
def check_eligibility(
    *,
    session: SessionDep,
    body: EligibilityCheckRequest,
) -> Any:
    stmt = select(EligibilityRule).where(EligibilityRule.is_active.is_(True))
    if body.service_id is not None:
        stmt = stmt.where(EligibilityRule.service_id == body.service_id)
    if body.scheme_id is not None:
        stmt = stmt.where(EligibilityRule.scheme_id == body.scheme_id)
    rules = session.scalars(stmt.order_by(EligibilityRule.sort_order.asc())).all()

    if not rules:
        return EligibilityCheckResponse(
            status="cannot_tell",
            reasons=["No eligibility rules have been configured for this item yet."],
            guidance_only=True,
        )

    failed_reasons: list[str] = []
    missing_required: list[str] = []
    passed_count = 0

    for rule in rules:
        val = body.answers.get(rule.question_key)
        is_missing = val is None or (isinstance(val, str) and val.strip() == "")
        if is_missing:
            if rule.is_required:
                missing_required.append(f"Missing answer for: {rule.question_text_en}")
            continue

        passed, reason = _evaluate_rule(rule, val)
        if passed:
            passed_count += 1
        elif reason:
            failed_reasons.append(reason)

    if failed_reasons:
        return EligibilityCheckResponse(
            status="likely_not_eligible",
            reasons=failed_reasons,
            guidance_only=True,
        )
    if missing_required:
        return EligibilityCheckResponse(
            status="cannot_tell",
            reasons=missing_required,
            guidance_only=True,
        )
    return EligibilityCheckResponse(
        status="likely_eligible",
        reasons=[f"All {passed_count} eligibility criteria satisfied (guidance only)."],
        guidance_only=True,
    )


# --- System Admin Scheme & Rule Management ---


@admin_schemes_router.get("/schemes", response_model=list[SchemeResponse])
def admin_list_schemes(
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
) -> Any:
    return session.scalars(select(Scheme).order_by(Scheme.created_at.desc())).all()


@admin_schemes_router.post(
    "/schemes", response_model=SchemeResponse, status_code=status.HTTP_201_CREATED
)
def admin_create_scheme(
    *,
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
    body: SchemeCreate,
) -> Any:
    scheme = Scheme(**body.model_dump())
    session.add(scheme)
    session.flush()
    log_audit(
        session,
        actor_id=current_user.id,
        action="create_scheme",
        target_resource_type="Scheme",
        target_resource_id=str(scheme.id),
        details={"title_en": scheme.title_en, "is_demo": scheme.is_demo},
    )
    session.commit()
    session.refresh(scheme)
    return scheme


@admin_schemes_router.patch("/schemes/{scheme_id}", response_model=SchemeResponse)
def admin_update_scheme(
    *,
    scheme_id: UUID,
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
    body: SchemeUpdate,
) -> Any:
    scheme = session.get(Scheme, scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")
    update_data = body.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(scheme, k, v)
    session.add(scheme)
    log_audit(
        session,
        actor_id=current_user.id,
        action="update_scheme",
        target_resource_type="Scheme",
        target_resource_id=str(scheme.id),
        details=list(update_data.keys()),
    )
    session.commit()
    session.refresh(scheme)
    return scheme


@admin_schemes_router.delete(
    "/schemes/{scheme_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response
)
def admin_delete_scheme(
    *,
    scheme_id: UUID,
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
) -> None:
    scheme = session.get(Scheme, scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")
    log_audit(
        session,
        actor_id=current_user.id,
        action="delete_scheme",
        target_resource_type="Scheme",
        target_resource_id=str(scheme.id),
        details={"title_en": scheme.title_en},
    )
    session.delete(scheme)
    session.commit()
    return None


@admin_schemes_router.get("/eligibility-rules", response_model=list[EligibilityRuleResponse])
def admin_list_eligibility_rules(
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
    service_id: UUID | None = None,
    scheme_id: UUID | None = None,
) -> Any:
    stmt = select(EligibilityRule)
    if service_id is not None:
        stmt = stmt.where(EligibilityRule.service_id == service_id)
    if scheme_id is not None:
        stmt = stmt.where(EligibilityRule.scheme_id == scheme_id)
    return session.scalars(stmt.order_by(EligibilityRule.sort_order.asc())).all()


@admin_schemes_router.post(
    "/eligibility-rules",
    response_model=EligibilityRuleResponse,
    status_code=status.HTTP_201_CREATED,
)
def admin_create_eligibility_rule(
    *,
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
    body: EligibilityRuleCreate,
) -> Any:
    rule = EligibilityRule(**body.model_dump())
    session.add(rule)
    session.flush()
    log_audit(
        session,
        actor_id=current_user.id,
        action="create_eligibility_rule",
        target_resource_type="EligibilityRule",
        target_resource_id=str(rule.id),
        details={"question_key": rule.question_key},
    )
    session.commit()
    session.refresh(rule)
    return rule


@admin_schemes_router.patch("/eligibility-rules/{rule_id}", response_model=EligibilityRuleResponse)
def admin_update_eligibility_rule(
    *,
    rule_id: UUID,
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
    body: EligibilityRuleUpdate,
) -> Any:
    rule = session.get(EligibilityRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Eligibility rule not found")
    update_data = body.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(rule, k, v)
    session.add(rule)
    log_audit(
        session,
        actor_id=current_user.id,
        action="update_eligibility_rule",
        target_resource_type="EligibilityRule",
        target_resource_id=str(rule.id),
        details=list(update_data.keys()),
    )
    session.commit()
    session.refresh(rule)
    return rule


@admin_schemes_router.delete(
    "/eligibility-rules/{rule_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def admin_delete_eligibility_rule(
    *,
    rule_id: UUID,
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
) -> None:
    rule = session.get(EligibilityRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Eligibility rule not found")
    log_audit(
        session,
        actor_id=current_user.id,
        action="delete_eligibility_rule",
        target_resource_type="EligibilityRule",
        target_resource_id=str(rule.id),
        details={"question_key": rule.question_key},
    )
    session.delete(rule)
    session.commit()
    return None
