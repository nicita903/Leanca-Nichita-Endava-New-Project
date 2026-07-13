from uuid import UUID
from datetime import date

from app.api.schemas.policy_schemas import PolicyCreate
from app.db.models import InsurancePolicy
from app.exceptions.car_exceptions import CarNotFoundError
from app.exceptions.policy_exceptions import PolicyOverlapError
from app.repositories.car_repository.base import CarRepository
from app.repositories.policy_repository.base import PolicyRepository
from app.utils.enums.status import Status
from app.api.schemas.pagination_schemas import PaginatedResponse
from app.exceptions.policy_exceptions import (ActivePolicyNotFoundError,PolicyOverlapError,)


class PolicyService:
    def __init__(
        self,
        policy_repository: PolicyRepository,
        car_repository: CarRepository,
    ):
        self.policy_repository = policy_repository
        self.car_repository = car_repository

    def get_policies(
            self,
            page: int,
            per_page: int,
            car_id: UUID | None = None,
            provider: str | None = None,
            policy_status: Status | None = None,
    ) -> PaginatedResponse:
        return self.policy_repository.get_policies(
            page=page,
            per_page=per_page,
            car_id=car_id,
            provider=provider,
            policy_status=policy_status,
        )

    def get_active_policy(
            self,
            car_id: UUID,
    ) -> InsurancePolicy:
        car = self.car_repository.get_car_by_id(car_id)

        if car is None:
            raise CarNotFoundError(car_id)

        policy = self.policy_repository.get_active_policy(
            car_id=car_id,
            on_date=date.today(),
        )

        if policy is None:
            raise ActivePolicyNotFoundError(car_id)

        return policy

    def create_policy(
        self,
        car_id: UUID,
        policy_data: PolicyCreate,
    ) -> InsurancePolicy:
        car = self.car_repository.get_car_by_id(car_id)

        if car is None:
            raise CarNotFoundError(car_id)

        has_overlap = (
            self.policy_repository.has_overlapping_policy(
                car_id=car_id,
                start_date=policy_data.start_date,
                end_date=policy_data.end_date,
            )
        )

        if has_overlap:
            raise PolicyOverlapError()

        policy = InsurancePolicy(
            car_id=car_id,
            provider=policy_data.provider,
            start_date=policy_data.start_date,
            end_date=policy_data.end_date,
            paid_amount=policy_data.paid_amount,
            status=Status.ACTIVE,
        )

        return self.policy_repository.create(policy)