"""Protected Floss HTTP endpoints and OpenAPI responses."""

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
    FLOSS_NOT_FOUND_RESPONSE,
    VALIDATION_PROBLEM_RESPONSE,
)
from app.schemas.schemas import FlossCreate, FlossResponse, FlossUpdate
from app.services.floss_service import FlossServiceABC

router = APIRouter()


def get_floss_service(request: Request) -> FlossServiceABC:
    return request.app.state.floss_service


@router.post(
    "",
    response_model=FlossResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add Floss to Stash",
    responses={
        **ADMIN_RESPONSES,
        409: CONFLICT_PROBLEM_RESPONSE,
        422: VALIDATION_PROBLEM_RESPONSE,
    },
)
def add_floss(
    floss_in: FlossCreate,
    _admin_user: AdminUser,
    service: FlossServiceABC = Depends(get_floss_service),
):
    return service.create(floss_in)


@router.get(
    "",
    response_model=List[FlossResponse],
    summary="List Floss Stash",
    responses=AUTHENTICATED_RESPONSES,
)
def get_all_floss(
    _current_user: CurrentUser,
    service: FlossServiceABC = Depends(get_floss_service),
):
    return service.get_all()


@router.get(
    "/{floss_id}",
    response_model=FlossResponse,
    summary="Get Floss by ID",
    responses={
        **AUTHENTICATED_RESPONSES,
        404: FLOSS_NOT_FOUND_RESPONSE,
        422: VALIDATION_PROBLEM_RESPONSE,
    },
)
def get_floss(
    floss_id: int,
    _current_user: CurrentUser,
    service: FlossServiceABC = Depends(get_floss_service),
):
    floss = service.get_by_id(floss_id)
    if not floss:
        raise ResourceNotFoundError(f"Floss entry with ID {floss_id} was not found.")
    return floss


@router.put(
    "/{floss_id}",
    response_model=FlossResponse,
    summary="Update Leftover thread",
    responses={
        **ADMIN_RESPONSES,
        404: FLOSS_NOT_FOUND_RESPONSE,
        409: CONFLICT_PROBLEM_RESPONSE,
        422: VALIDATION_PROBLEM_RESPONSE,
    },
)
def update_floss(
    floss_id: int,
    floss_in: FlossUpdate,
    _admin_user: AdminUser,
    service: FlossServiceABC = Depends(get_floss_service),
):
    return service.update(floss_id, floss_in)
