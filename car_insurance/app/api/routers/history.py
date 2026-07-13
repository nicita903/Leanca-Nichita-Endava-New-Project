from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_history_service
from app.api.responses import error_responses
from app.api.schemas.history_schemas import (
    HistoryItem,
    HistoryItemType,
)
from app.services.history_service import HistoryService


history_router = APIRouter(
    prefix="/api",
    tags=["History"],
)


@history_router.get(
    "/cars/{car_id}/history",
    response_model=list[HistoryItem],
    summary="Get car history",
    description=(
        "Returns policies and claims for a car "
        "in chronological order."
    ),
    responses=error_responses(
        404,
        422,
        500,
    ),
)
def get_car_history(
    car_id: UUID,
    history_type: HistoryItemType | None = Query(
        default=None,
        alias="type",
    ),
    history_service: HistoryService = Depends(
        get_history_service
    ),
) -> list[HistoryItem]:
    return history_service.get_car_history(
        car_id=car_id,
        history_type=history_type,
    )