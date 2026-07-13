from datetime import date
from uuid import UUID

from app.api.schemas.insurance_validity_schemas import (
    InsuranceValidityResponse,
)
from app.exceptions.car_exceptions import CarNotFoundError
from app.exceptions.policy_exceptions import (
    InsuranceValidityDateError,
)
from app.repositories.car_repository.base import CarRepository
from app.repositories.policy_repository.base import PolicyRepository


class ValidityService:
    def __init__(
        self,
        car_repository: CarRepository,
        policy_repository: PolicyRepository,
    ):
        self.car_repository = car_repository
        self.policy_repository = policy_repository

    def check_insurance_validity(
        self,
        car_id: UUID,
        requested_date: date,
    ) -> InsuranceValidityResponse:
        if (
            requested_date.year < 1900
            or requested_date.year > 2100
        ):
            raise InsuranceValidityDateError()

        car = self.car_repository.get_car_by_id(car_id)

        if car is None:
            raise CarNotFoundError(car_id)

        is_valid = self.policy_repository.has_valid_policy(
            car_id=car_id,
            on_date=requested_date,
        )

        return InsuranceValidityResponse(
            car_id=car_id,
            date=requested_date,
            valid=is_valid,
        )