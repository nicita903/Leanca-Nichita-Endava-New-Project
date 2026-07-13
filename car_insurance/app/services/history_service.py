from datetime import date
from uuid import UUID

from app.api.schemas.history_schemas import (
    ClaimHistoryItem,
    HistoryItem,
    HistoryItemType,
    PolicyHistoryItem,
)
from app.exceptions.car_exceptions import CarNotFoundError
from app.repositories.car_repository.base import CarRepository
from app.repositories.claim_repository.base import ClaimRepository
from app.repositories.policy_repository.base import PolicyRepository


class HistoryService:
    def __init__(
        self,
        car_repository: CarRepository,
        policy_repository: PolicyRepository,
        claim_repository: ClaimRepository,
    ):
        self.car_repository = car_repository
        self.policy_repository = policy_repository
        self.claim_repository = claim_repository

    def get_car_history(
        self,
        car_id: UUID,
        history_type: HistoryItemType | None = None,
    ) -> list[HistoryItem]:
        car = self.car_repository.get_car_by_id(car_id)

        if car is None:
            raise CarNotFoundError(car_id)

        history: list[tuple[date, HistoryItem]] = []

        if history_type in (
            None,
            HistoryItemType.POLICY,
        ):
            policies = self.policy_repository.get_by_car_id(
                car_id
            )

            for policy in policies:
                history.append(
                    (
                        policy.start_date,
                        PolicyHistoryItem(
                            policy_id=policy.id,
                            start_date=policy.start_date,
                            end_date=policy.end_date,
                            provider=policy.provider,
                            paid_amount=policy.paid_amount,
                            status=policy.status,
                        ),
                    )
                )

        if history_type in (
            None,
            HistoryItemType.CLAIM,
        ):
            claims = self.claim_repository.get_by_car_id(
                car_id
            )

            for claim in claims:
                history.append(
                    (
                        claim.claim_date,
                        ClaimHistoryItem(
                            claim_id=claim.id,
                            claim_date=claim.claim_date,
                            amount=claim.amount,
                            description=claim.description,
                        ),
                    )
                )

        history.sort(key=lambda item: item[0])

        return [
            history_item
            for _, history_item in history
        ]