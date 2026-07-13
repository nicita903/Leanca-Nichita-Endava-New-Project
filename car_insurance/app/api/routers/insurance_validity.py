from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_validity_service
from app.api.responses import error_responses
from app.api.schemas.insurance_validity_schemas import (
    InsuranceValidityResponse,
)
from app.services.validity_service import ValidityService


insurance_validity_router = APIRouter(
    prefix="/api",
    tags=["Insurance Validity"],
)


@insurance_validity_router.get(
    "/cars/{car_id}/insurance-valid",
    response_model=InsuranceValidityResponse,
    summary="Check insurance validity",
    description=(
        "Checks whether a car had a valid insurance "
        "policy on the requested date."
    ),
    responses=error_responses(
        404,
        422,
        500,
    ),
)
def check_insurance_validity(
    car_id: UUID,
    requested_date: date = Query(
        ...,
        alias="date",
    ),
    validity_service: ValidityService = Depends(
        get_validity_service
    ),
) -> InsuranceValidityResponse:
    return validity_service.check_insurance_validity(
        car_id=car_id,
        requested_date=requested_date,
    )