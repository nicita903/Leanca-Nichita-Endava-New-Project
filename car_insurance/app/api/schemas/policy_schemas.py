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

from app.exceptions.policy_exceptions import PolicyValidationError
from app.utils.date_validator import DateValidator
from app.utils.enums.status import Status


_PROVIDER_PATTERN = re.compile(
    r"^[A-Za-z0-9]+(?: [A-Za-z0-9]+)*$"
)


class PolicyCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    provider: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    start_date: date = Field(alias="startDate")
    end_date: date = Field(alias="endDate")

    paid_amount: Decimal = Field(
        gt=0,
        le=1_000_000,
        validation_alias=AliasChoices(
            "paid_amount",
            "paidAmount",
        ),
    )

    @field_validator("provider")
    @classmethod
    def validate_provider(
        cls,
        provider: str | None,
    ) -> str | None:
        if provider is None:
            return None

        provider = provider.strip()

        if not _PROVIDER_PATTERN.fullmatch(provider):
            raise PolicyValidationError(
                "Provider must contain only letters and numbers "
                "separated by single spaces"
            )

        return provider

    @model_validator(mode="after")
    def validate_dates(self) -> "PolicyCreate":
        DateValidator.ensure_date_year_between(
            self.start_date,
            DateValidator.MIN_YEAR,
            DateValidator.MAX_POLICY_YEAR,
            PolicyValidationError(
                "startDate year must be between 1900 and 2100"
            ),
        )

        DateValidator.ensure_date_year_between(
            self.end_date,
            DateValidator.MIN_YEAR,
            DateValidator.MAX_POLICY_YEAR,
            PolicyValidationError(
                "endDate year must be between 1900 and 2100"
            ),
        )

        DateValidator.ensure_end_date_not_before_start_date(
            self.start_date,
            self.end_date,
            PolicyValidationError(
                "endDate must be greater than or equal to startDate"
            ),
        )

        return self


class PolicyResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    id: UUID

    car_id: UUID = Field(
        serialization_alias="carId",
    )

    provider: str | None

    start_date: date = Field(
        serialization_alias="startDate",
    )

    end_date: date = Field(
        serialization_alias="endDate",
    )

    paid_amount: Decimal
    status: Status