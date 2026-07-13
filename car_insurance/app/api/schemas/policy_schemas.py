import re
from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.utils.enums.status import Status


PROVIDER_PATTERN = re.compile(
    r"^[A-Za-z0-9]+(?: [A-Za-z0-9]+)*$"
)


class PolicyCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    provider: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    start_date: date = Field(
        alias="startDate",
    )

    end_date: date = Field(
        alias="endDate",
    )

    paid_amount: Decimal = Field(
        gt=0,
        le=1_000_000,
        validation_alias=AliasChoices(
            "paid_amount",
            "paidAmount",
        ),
    )

    @field_validator("provider", mode="before")
    @classmethod
    def validate_provider(
            cls,
            value: object,
    ) -> object:
        if not isinstance(value, str):
            return value

        value = value.strip()

        if not PROVIDER_PATTERN.fullmatch(value):
            raise ValueError(
                "Provider must contain only letters and numbers "
                "separated by single spaces"
            )

        return value

    @field_validator("start_date", "end_date")
    @classmethod
    def validate_year(cls, value: date) -> date:
        if value.year < 1900 or value.year > 2100:
            raise ValueError(
                "Date year must be between 1900 and 2100"
            )

        return value

    @model_validator(mode="after")
    def validate_date_order(self) -> "PolicyCreate":
        if self.end_date < self.start_date:
            raise ValueError(
                "endDate must be greater than or equal to startDate"
            )

        return self


class PolicyResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    id: UUID

    car_id: UUID = Field(
        alias="carId",
    )

    provider: str | None

    start_date: date = Field(
        alias="startDate",
    )

    end_date: date = Field(
        alias="endDate",
    )

    paid_amount: Decimal
    status: Status