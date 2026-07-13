from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class ClaimCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    claim_date: date = Field(
        alias="claimDate",
    )

    description: str = Field(
        min_length=1,
        max_length=2000,
    )

    amount: Decimal = Field(
        gt=0,
        le=1_000_000,
    )

    @field_validator("description", mode="before")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("claim_date")
    @classmethod
    def validate_claim_date(cls, value: date) -> date:
        if value.year < 1900:
            raise ValueError(
                "claimDate must be greater than or equal to 1900-01-01"
            )

        if value > date.today():
            raise ValueError(
                "claimDate cannot be in the future"
            )

        return value


class ClaimResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    id: UUID

    car_id: UUID = Field(
        alias="carId",
    )

    claim_date: date = Field(
        alias="claimDate",
    )

    description: str
    amount: Decimal