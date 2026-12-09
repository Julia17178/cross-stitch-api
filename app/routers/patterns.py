"""Protected Pattern HTTP endpoints and OpenAPI responses."""

from typing import List
from fastapi import APIRouter, Depends, Request, status

from app.auth.dependencies import (
    ADMIN_RESPONSES,
    AUTHENTICATED_RESPONSES,
    AdminUser,
    CurrentUser,
)
from app.core.exceptions import ResourceNotFoundError
from app.schemas.problem_details import (
    CONFLICT_PROBLEM_RESPONSE,
    PATTERN_NOT_FOUND_RESPONSE,
    VALIDATION_PROBLEM_RESPONSE,
)
from app.schemas.schemas import (
    PatternCreate,
    PatternResponse,
    PatternUpdate,
    ShoppingListResponse,
)
from app.services.pattern_service import PatternServiceABC

router = APIRouter()


def get_pattern_service(request: Request) -> PatternServiceABC:
    return request.app.state.pattern_service


@router.post(
    "",
    response_model=PatternResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Catalog a Pattern",
    responses={
        **ADMIN_RESPONSES,
        409: CONFLICT_PROBLEM_RESPONSE,
        422: VALIDATION_PROBLEM_RESPONSE,
    },
)
def create_pattern(
    pattern_in: PatternCreate,
    _admin_user: AdminUser,
    service: PatternServiceABC = Depends(get_pattern_service),
):
    return service.create(pattern_in)


@router.get(
    "",
    response_model=List[PatternResponse],
    summary="List All Patterns",
    responses=AUTHENTICATED_RESPONSES,
)
def get_all_patterns(
    _current_user: CurrentUser,
    service: PatternServiceABC = Depends(get_pattern_service),
):
    return service.get_all()


@router.get(
    "/{pattern_id}",
    response_model=PatternResponse,
    summary="Get Pattern by ID",
    responses={
        **AUTHENTICATED_RESPONSES,
        404: PATTERN_NOT_FOUND_RESPONSE,
        422: VALIDATION_PROBLEM_RESPONSE,
    },
)
def get_pattern(
    pattern_id: int,
    _current_user: CurrentUser,
    service: PatternServiceABC = Depends(get_pattern_service),
):
    pattern = service.get_by_id(pattern_id)
    if not pattern:
        raise ResourceNotFoundError(f"Pattern with ID {pattern_id} was not found.")
    return pattern


@router.get(
    "/{pattern_id}/shopping-list",
    response_model=ShoppingListResponse,
    summary="Check Needed vs. Leftover Floss",
    responses={
        **AUTHENTICATED_RESPONSES,
        404: PATTERN_NOT_FOUND_RESPONSE,
        422: VALIDATION_PROBLEM_RESPONSE,
    },
)
def get_pattern_shopping_list(
    pattern_id: int,
    _current_user: CurrentUser,
    service: PatternServiceABC = Depends(get_pattern_service),
):
    return service.get_shopping_list(pattern_id)


@router.put(
    "/{pattern_id}",
    response_model=PatternResponse,
    summary="Update a Pattern",
    responses={
        **ADMIN_RESPONSES,
        404: PATTERN_NOT_FOUND_RESPONSE,
        409: CONFLICT_PROBLEM_RESPONSE,
        422: VALIDATION_PROBLEM_RESPONSE,
    },
)
def update_pattern(
    pattern_id: int,
    pattern_in: PatternUpdate,
    _admin_user: AdminUser,
    service: PatternServiceABC = Depends(get_pattern_service),
):
    return service.update(pattern_id, pattern_in)


@router.delete(
    "/{pattern_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a Pattern",
    responses={
        **ADMIN_RESPONSES,
        404: PATTERN_NOT_FOUND_RESPONSE,
        422: VALIDATION_PROBLEM_RESPONSE,
    },
)
def delete_pattern(
    pattern_id: int,
    _admin_user: AdminUser,
    service: PatternServiceABC = Depends(get_pattern_service),
):
    service.delete(pattern_id)
