from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.repositories.owner_repository.sqlalchemy_owner_repository import SqlAlchemyOwnerRepository
from app.services.car_service import CarService
from app.services.owner_service import OwnerService
from app.repositories.car_repository.sqlalchemy_car_repository import (SqlAlchemyCarRepository,)
from app.repositories.policy_repository.sqlalchemy_policy_repository import (
    SqlAlchemyPolicyRepository,
)
from app.services.policy_service import PolicyService
from app.repositories.claim_repository.sqlalchemy_claim_repository import (
    SqlAlchemyClaimRepository,
)
from app.services.claim_service import ClaimService
from app.services.history_service import HistoryService
from app.services.validity_service import ValidityService


def get_car_service(
    db: Session = Depends(get_db),
) -> CarService:
    car_repository = SqlAlchemyCarRepository(db)
    owner_repository = SqlAlchemyOwnerRepository(db)

    return CarService(
        repository=car_repository,
        owner_repository=owner_repository,
    )


def get_owner_service(
        db: Session = Depends(get_db),
) -> OwnerService:
    owner_repository = SqlAlchemyOwnerRepository(db)

    return OwnerService(owner_repository)

def get_policy_service(
    db: Session = Depends(get_db),
) -> PolicyService:
    policy_repository = SqlAlchemyPolicyRepository(db)
    car_repository = SqlAlchemyCarRepository(db)

    return PolicyService(
        policy_repository=policy_repository,
        car_repository=car_repository,
    )

def get_claim_service(
    db: Session = Depends(get_db),
) -> ClaimService:
    claim_repository = SqlAlchemyClaimRepository(db)
    car_repository = SqlAlchemyCarRepository(db)

    return ClaimService(
        claim_repository=claim_repository,
        car_repository=car_repository,
    )

def get_history_service(
    db: Session = Depends(get_db),
) -> HistoryService:
    car_repository = SqlAlchemyCarRepository(db)
    policy_repository = SqlAlchemyPolicyRepository(db)
    claim_repository = SqlAlchemyClaimRepository(db)

    return HistoryService(
        car_repository=car_repository,
        policy_repository=policy_repository,
        claim_repository=claim_repository,
    )

def get_validity_service(
    db: Session = Depends(get_db),
) -> ValidityService:
    car_repository = SqlAlchemyCarRepository(db)
    policy_repository = SqlAlchemyPolicyRepository(db)

    return ValidityService(
        car_repository=car_repository,
        policy_repository=policy_repository,
    )