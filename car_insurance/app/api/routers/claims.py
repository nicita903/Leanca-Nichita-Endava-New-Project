from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.deps import get_claim_service
from app.api.responses import error_responses
from app.api.schemas.claim_schemas import (
    ClaimCreate,
    ClaimResponse,
)
from app.services.claim_service import ClaimService


claims_router = APIRouter(
    prefix="/api",
    tags=["Claims"],
)


@claims_router.post(
    "/cars/{car_id}/claims",
    response_model=ClaimResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register claim",
    description="Creates a claim for an existing car.",
    responses=error_responses(
        404,
        422,
        500,
    ),
)
def create_claim(
    car_id: UUID,
    claim_data: ClaimCreate,
    claim_service: ClaimService = Depends(
        get_claim_service
    ),
) -> ClaimResponse:
    return claim_service.create_claim(
        car_id=car_id,
        claim_data=claim_data,
    )