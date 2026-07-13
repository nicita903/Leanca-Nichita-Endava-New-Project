from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import InsurancePolicy
from app.repositories.policy_repository.base import PolicyRepository


class SqlAlchemyPolicyRepository(PolicyRepository):
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        policy: InsurancePolicy,
    ) -> InsurancePolicy:
        self.db.add(policy)
        self.db.commit()
        self.db.refresh(policy)

        return policy

    def has_overlapping_policy(
        self,
        car_id: UUID,
        start_date: date,
        end_date: date,
    ) -> bool:
        statement = select(InsurancePolicy.id).where(
            InsurancePolicy.car_id == car_id,
            InsurancePolicy.start_date <= end_date,
            InsurancePolicy.end_date >= start_date,
        )

        policy_id = self.db.scalar(statement)

        return policy_id is not None

    def get_by_car_id(
            self,
            car_id: UUID,
    ) -> list[InsurancePolicy]:
        statement = (
            select(InsurancePolicy)
            .where(InsurancePolicy.car_id == car_id)
            .order_by(InsurancePolicy.start_date)
        )

        return list(
            self.db.scalars(statement).all()
        )