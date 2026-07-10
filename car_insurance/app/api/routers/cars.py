from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_car_service
from app.api.responses import error_responses
from app.api.schemas.car_schemas import CarResponse
from app.api.schemas.pagination_schemas import PaginatedResponse
from app.services.car_service import CarService
from app.utils.enums.car_category import CarCategory

cars_router = APIRouter(prefix="/api/cars", tags=["Cars"])


@cars_router.get(
    "",
    response_model=PaginatedResponse[CarResponse],
    summary="Get cars",
    description=(
        "Returns cars together with their owners. "
        "Can filter by make, model, category and owner ID."
    ),
    responses=error_responses(400, 500),
)
def get_cars(
    page: int = Query(
        default=1,
        ge=1,
    ),
    per_page: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    make: str | None = Query(
        default=None,
        max_length=150,
    ),
    model: str | None = Query(
        default=None,
        max_length=150,
    ),
    category: CarCategory | None = Query(
        default=None,
    ),
    owner_id: UUID | None = Query(
        default=None,
    ),
    car_service: CarService = Depends(
        get_car_service,
    ),
) -> PaginatedResponse[CarResponse]:
    return car_service.get_cars(
        page=page,
        per_page=per_page,
        make=make,
        model=model,
        category=category,
        owner_id=owner_id,
    )

@cars_router.get(
    "/cars-categories",
    response_model=list[str],
    summary="Get car categories",
    description="Returns the available car categories.",
)
def get_car_categories(car_service: CarService = Depends(get_car_service),
                       ) -> list[str]:
    return car_service.get_categories()
