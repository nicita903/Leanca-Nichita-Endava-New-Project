from sqlalchemy.orm import Session
from uuid import UUID

from sqlalchemy import select
from app.db.models import Claim
from app.repositories.claim_repository.base import ClaimRepository


class SqlAlchemyClaimRepository(ClaimRepository):
    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        claim: Claim,
    ) -> Claim:
        self.db.add(claim)
        self.db.commit()
        self.db.refresh(claim)

        return claim

    def get_by_car_id(
            self,
            car_id: UUID,
    ) -> list[Claim]:
        statement = (
            select(Claim)
            .where(Claim.car_id == car_id)
            .order_by(Claim.claim_date)
        )

        return list(
            self.db.scalars(statement).all()
        )