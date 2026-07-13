from datetime import date
from typing import Protocol
from uuid import UUID

from app.api.schemas.pagination_schemas import PaginatedResponse
from app.db.models import InsurancePolicy
from app.utils.enums.status import Status


class PolicyRepository(Protocol):
    def get_policies(
        self,
        page: int,
        per_page: int,
        car_id: UUID | None = None,
        provider: str | None = None,
        policy_status: Status | None = None,
    ) -> PaginatedResponse:
        ...

    def create(
        self,
        policy: InsurancePolicy,
    ) -> InsurancePolicy:
        ...

    def has_overlapping_policy(
        self,
        car_id: UUID,
        start_date: date,
        end_date: date,
    ) -> bool:
        ...

    def get_by_car_id(
            self,
            car_id: UUID,
    ) -> list[InsurancePolicy]:
        ...

    def get_active_policy(
            self,
            car_id: UUID,
            on_date: date,
    ) -> InsurancePolicy | None:
        ...

    def has_valid_policy(
            self,
            car_id: UUID,
            on_date: date,
    ) -> bool:
        ...