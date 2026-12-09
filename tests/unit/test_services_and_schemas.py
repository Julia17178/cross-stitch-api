"""Unit tests for Pydantic schemas, auth dependencies, and service implementations."""

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import ValidationError

from app.auth.dependencies import get_current_user, require_admin
from app.auth.users import AuthenticatedUser, Role, get_demo_token_for_role
from app.core.config import Settings
from app.core.exceptions import DataConflictError, ResourceNotFoundError
from app.schemas.schemas import FlossCreate, FlossUpdate, PatternCreate, PatternUpdate
from app.services.floss_service import InMemoryFlossService
from app.services.pattern_service import InMemoryPatternService

def test_pattern_create_trims_whitespace_and_enforces_max_colors() -> None:
    pattern = PatternCreate(
        title="  Starry Night  ",
        designer="  Dimensions  ",
        fabric_count=14,
        grid_width=200,
        grid_height=250,
        colors=["DMC 310", "DMC 820"],
    )
    assert pattern.title == "Starry Night"
    assert pattern.designer == "Dimensions"

    with pytest.raises(ValidationError):
        PatternCreate(
            title="Too Many Colors",
            designer="DMC",
            fabric_count=14,
            grid_width=100,
            grid_height=100,
            colors=[f"DMC {i}" for i in range(21)],
        )

def test_auth_dependencies_enforce_member_and_admin_roles() -> None:
    settings = Settings()
    member_creds = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials=get_demo_token_for_role(Role.MEMBER, settings)
    )
    admin_creds = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials=get_demo_token_for_role(Role.ADMIN, settings)
    )

    member_user = get_current_user(credentials=member_creds, settings=settings)
    admin_user = get_current_user(credentials=admin_creds, settings=settings)
    assert member_user == AuthenticatedUser(username="member", role=Role.MEMBER)
    assert require_admin(admin_user) == admin_user

    with pytest.raises(HTTPException) as exc_info:
        require_admin(member_user)
    assert exc_info.value.status_code == 403

def test_in_memory_services_crud_conflicts_and_shopping_list() -> None:
    floss_service = InMemoryFlossService()
    pattern_service = InMemoryPatternService(floss_service)

    floss_service.create(FlossCreate(dmc_code="DMC 310", color_name="Black", thread_owned=2))
    floss_service.create(FlossCreate(dmc_code="DMC 820", color_name="Royal Blue", thread_owned=0))

    with pytest.raises(DataConflictError):
        floss_service.create(FlossCreate(dmc_code="DMC 310", color_name="Black", thread_owned=1))

    created = pattern_service.create(
        PatternCreate(
            title="Night Sky",
            designer="Dimensions",
            fabric_count=14,
            grid_width=100,
            grid_height=100,
            colors=["DMC 310", "DMC 820", "DMC 666"],
        )
    )
    assert created["id"] == 1

    with pytest.raises(DataConflictError):
        pattern_service.create(
            PatternCreate(
                title="Night Sky",
                designer="Dimensions",
                fabric_count=14,
                grid_width=100,
                grid_height=100,
            )
        )

    shopping = pattern_service.get_shopping_list(1)
    assert shopping["ready_to_stitch"] is False
    assert shopping["need_to_buy"] == ["DMC 820", "DMC 666"]
    assert shopping["already_have"] == [{"dmc_code": "DMC 310", "thread_left": 2}]

    pattern_service.update(
        1,
        PatternUpdate(
            title="Night Sky Updated",
            designer="Dimensions",
            fabric_count=16,
            grid_width=100,
            grid_height=100,
            colors=["DMC 310"],
        ),
    )
    assert pattern_service.get_shopping_list(1)["ready_to_stitch"] is True

    pattern_service.delete(1)
    with pytest.raises(ResourceNotFoundError):
        pattern_service.delete(1)
    with pytest.raises(ResourceNotFoundError):
        floss_service.update(999, FlossUpdate(dmc_code="DMC 999", color_name="None", thread_owned=1))
