import re
from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.utils.enums.car_category import CarCategory


_VIN_PATTERN = re.compile(r"^[A-Za-z0-9]+$")
_NAME_PATTERN = re.compile(r"^[A-Za-z0-9]+(?: [A-Za-z0-9]+)*$")


class CarCreate(BaseModel):
    vin: str = Field(min_length=1, max_length=16)
    make: str | None = Field(default=None, min_length=1, max_length=150)
    model: str | None = Field(default=None, min_length=1, max_length=150)

    year_of_manufacture: int = Field(
        alias="yearOfManufacture",
        ge=1900,
        le=date.today().year,
    )

    owner_id: UUID = Field(alias="ownerId")

    power: int = Field(ge=1, le=500)
    cc: int = Field(ge=1, le=10_000)
    category: CarCategory | None = None

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("vin")
    @classmethod
    def validate_vin(cls, vin: str) -> str:
        vin = vin.strip().upper()

        if not _VIN_PATTERN.fullmatch(vin):
            raise ValueError(
                "VIN must contain only letters and numbers"
            )

        return vin

    @field_validator("make", "model")
    @classmethod
    def validate_make_and_model(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not _NAME_PATTERN.fullmatch(value):
            raise ValueError(
                "Value must contain only letters, numbers "
                "and single spaces"
            )

        return value


class OwnerForCarResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str | None


class CarResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    id: UUID
    vin: str
    make: str | None
    model: str | None

    year_of_manufacture: int = Field(
        serialization_alias="yearOfManufacture"
    )

    power: int
    cc: int
    category: CarCategory | None
    owner: OwnerForCarResponse