from typing import Protocol

from app.db.models import Claim


class ClaimRepository(Protocol):
    def create(
        self,
        claim: Claim,
    ) -> Claim:
        ...