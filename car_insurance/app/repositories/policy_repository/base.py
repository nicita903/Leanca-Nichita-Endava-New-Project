from datetime import date
from typing import Protocol
from uuid import UUID

from app.db.models import InsurancePolicy


class PolicyRepository(Protocol):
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