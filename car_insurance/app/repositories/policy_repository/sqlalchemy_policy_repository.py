from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.sql import Select

from app.repositories.paginator import PaginationRepositoryMixin
from app.utils.enums.status import Status
from app.db.models import InsurancePolicy
from app.repositories.policy_repository.base import PolicyRepository


class SqlAlchemyPolicyRepository(PaginationRepositoryMixin, PolicyRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_policies(
            self,
            page: int,
            per_page: int,
            car_id: UUID | None = None,
            provider: str | None = None,
            policy_status: Status | None = None,
    ):
        statement = select(InsurancePolicy)

        statement = self._apply_filters(
            statement=statement,
            car_id=car_id,
            provider=provider,
            policy_status=policy_status,
        )

        statement = statement.order_by(
            InsurancePolicy.start_date.desc(),
            InsurancePolicy.id,
        )

        return self.paginate_query(
            statement,
            page=page,
            per_page=per_page,
        )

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
    def _apply_filters(
            self,
            statement: Select,
            car_id: UUID | None = None,
            provider: str | None = None,
            policy_status: Status | None = None,
    ) -> Select:
        filters = []

        if car_id is not None:
            filters.append(
                InsurancePolicy.car_id == car_id
            )

        if provider:
            escaped_provider = (
                provider
                .replace("\\", "\\\\")
                .replace("%", "\\%")
                .replace("_", "\\_")
            )

            filters.append(
                InsurancePolicy.provider.ilike(
                    f"%{escaped_provider}%",
                    escape="\\",
                )
            )

        if policy_status is not None:
            filters.append(
                InsurancePolicy.status == policy_status
            )

        if not filters:
            return statement

        return statement.where(*filters)

    def get_active_policy(
            self,
            car_id: UUID,
            on_date: date,
    ) -> InsurancePolicy | None:
        statement = (
            select(InsurancePolicy)
            .where(
                InsurancePolicy.car_id == car_id,
                InsurancePolicy.start_date <= on_date,
                InsurancePolicy.end_date >= on_date,
                InsurancePolicy.status == Status.ACTIVE,
            )
            .order_by(
                InsurancePolicy.start_date.desc()
            )
        )

        return self.db.scalar(statement)

    def has_valid_policy(
            self,
            car_id: UUID,
            on_date: date,
    ) -> bool:
        statement = select(InsurancePolicy.id).where(
            InsurancePolicy.car_id == car_id,
            InsurancePolicy.start_date <= on_date,
            InsurancePolicy.end_date >= on_date,
        )

        policy_id = self.db.scalar(statement)

        return policy_id is not None
