from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class InsuranceValidityResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )

    car_id: UUID = Field(
        alias="carId",
    )

    date: date
    valid: bool