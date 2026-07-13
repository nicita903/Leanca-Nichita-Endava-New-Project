from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from app.api.deps import get_policy_service
from app.api.responses import error_responses
from app.api.schemas.policy_schemas import (PolicyCreate,PolicyResponse,)
from app.services.policy_service import PolicyService
from app.api.schemas.pagination_schemas import PaginatedResponse
from app.utils.enums.status import Status


policies_router = APIRouter(
    prefix="/api",
    tags=["Policies"],
)


@policies_router.post(
    "/cars/{car_id}/policies",
    response_model=PolicyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create insurance policy",
    description=(
        "Creates an insurance policy for an existing car. "
        "Overlapping policies are not allowed."
    ),
    responses=error_responses(
        404,
        409,
        422,
        500,
    ),
)

def create_policy(
    car_id: UUID,
    policy_data: PolicyCreate,
    policy_service: PolicyService = Depends(
        get_policy_service
    ),
) -> PolicyResponse:
    return policy_service.create_policy(
        car_id=car_id,
        policy_data=policy_data,
    )

@policies_router.get(
    "/policies/active-policy",
    response_model=PolicyResponse,
    summary="Get active policy",
    description=(
        "Returns the currently active insurance "
        "policy for a car."
    ),
    responses=error_responses(
        404,
        422,
        500,
    ),
)
def get_active_policy(
    car_id: UUID = Query(...),
    policy_service: PolicyService = Depends(
        get_policy_service
    ),
) -> PolicyResponse:
    return policy_service.get_active_policy(
        car_id=car_id,
    )
@policies_router.get(
    "/policies",
    response_model=PaginatedResponse[PolicyResponse],
    summary="Get policies",
    description=(
        "Returns insurance policies. "
        "Can filter by car ID, provider and status."
    ),
    responses=error_responses(
        400,
        422,
        500,
    ),
)
def get_policies(
    page: int = Query(
        default=1,
        ge=1,
    ),
    per_page: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    car_id: UUID | None = Query(
        default=None,
    ),
    provider: str | None = Query(
        default=None,
        max_length=150,
    ),
    policy_status: Status | None = Query(
        default=None,
        alias="status",
    ),
    policy_service: PolicyService = Depends(
        get_policy_service
    ),
) -> PaginatedResponse[PolicyResponse]:
    return policy_service.get_policies(
        page=page,
        per_page=per_page,
        car_id=car_id,
        provider=provider,
        policy_status=policy_status,
    )