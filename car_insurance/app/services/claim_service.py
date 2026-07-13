from uuid import UUID

from app.api.schemas.claim_schemas import ClaimCreate
from app.db.models import Claim
from app.exceptions.car_exceptions import CarNotFoundError
from app.repositories.car_repository.base import CarRepository
from app.repositories.claim_repository.base import ClaimRepository


class ClaimService:
    def __init__(
        self,
        claim_repository: ClaimRepository,
        car_repository: CarRepository,
    ):
        self.claim_repository = claim_repository
        self.car_repository = car_repository

    def create_claim(
        self,
        car_id: UUID,
        claim_data: ClaimCreate,
    ) -> Claim:
        car = self.car_repository.get_car_by_id(car_id)

        if car is None:
            raise CarNotFoundError(car_id)

        claim = Claim(
            car_id=car_id,
            claim_date=claim_data.claim_date,
            description=claim_data.description,
            amount=claim_data.amount,
        )

        return self.claim_repository.create(claim)