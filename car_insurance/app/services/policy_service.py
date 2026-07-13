import logging
from datetime import date
from uuid import UUID

from app.api.schemas.pagination_schemas import PaginatedResponse
from app.api.schemas.policy_schemas import PolicyCreate, PolicyResponse
from app.db.models import InsurancePolicy
from app.exceptions.car_exceptions import CarNotFoundError
from app.exceptions.policy_exceptions import (
    ActivePolicyNotFoundError,
    PolicyOverlapError,
)
from app.repositories.car_repository.base import CarRepository
from app.repositories.policy_repository.base import PolicyRepository
from app.utils.enums.status import Status


logger = logging.getLogger(__name__)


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
    ) -> PaginatedResponse[PolicyResponse]:
        logger.info(
            "Getting policies: page=%s per_page=%s "
            "car_id=%s provider=%s status=%s",
            page,
            per_page,
            car_id,
            provider,
            policy_status,
        )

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
        logger.info(
            "Getting active policy: car_id=%s",
            car_id,
        )

        car = self.car_repository.get_car_by_id(car_id)

        if car is None:
            logger.warning(
                "Cannot get active policy because car was not found: "
                "car_id=%s",
                car_id,
            )
            raise CarNotFoundError(car_id)

        policy = self.policy_repository.get_active_policy(
            car_id=car_id,
            on_date=date.today(),
        )

        if policy is None:
            logger.warning(
                "Active policy not found: car_id=%s",
                car_id,
            )
            raise ActivePolicyNotFoundError(car_id)

        logger.info(
            "Active policy found: policy_id=%s car_id=%s",
            policy.id,
            car_id,
        )

        return policy

    def create_policy(
        self,
        car_id: UUID,
        policy_data: PolicyCreate,
    ) -> InsurancePolicy:
        logger.info(
            "Creating policy: car_id=%s provider=%s "
            "start_date=%s end_date=%s",
            car_id,
            policy_data.provider,
            policy_data.start_date,
            policy_data.end_date,
        )

        car = self.car_repository.get_car_by_id(car_id)

        if car is None:
            logger.warning(
                "Policy creation failed because car was not found: "
                "car_id=%s",
                car_id,
            )
            raise CarNotFoundError(car_id)

        has_overlap = (
            self.policy_repository.has_overlapping_policy(
                car_id=car_id,
                start_date=policy_data.start_date,
                end_date=policy_data.end_date,
            )
        )

        if has_overlap:
            logger.warning(
                "Policy creation rejected because dates overlap: "
                "car_id=%s start_date=%s end_date=%s",
                car_id,
                policy_data.start_date,
                policy_data.end_date,
            )
            raise PolicyOverlapError()

        policy = InsurancePolicy(
            car_id=car_id,
            provider=policy_data.provider,
            start_date=policy_data.start_date,
            end_date=policy_data.end_date,
            paid_amount=policy_data.paid_amount,
            status=Status.ACTIVE,
        )

        created_policy = self.policy_repository.create(policy)

        logger.info(
            "Policy created successfully: policy_id=%s car_id=%s",
            created_policy.id,
            car_id,
        )

        return created_policy