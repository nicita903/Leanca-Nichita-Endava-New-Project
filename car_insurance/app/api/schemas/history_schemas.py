from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.utils.enums.status import Status


class HistoryItemType(str, Enum):
    POLICY = "POLICY"
    CLAIM = "CLAIM"


class PolicyHistoryItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    type: Literal["POLICY"] = "POLICY"

    policy_id: UUID = Field(
        alias="policyId",
    )

    start_date: date = Field(
        alias="startDate",
    )

    end_date: date = Field(
        alias="endDate",
    )

    provider: str | None
    paid_amount: Decimal
    status: Status


class ClaimHistoryItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    type: Literal["CLAIM"] = "CLAIM"

    claim_id: UUID = Field(
        alias="claimId",
    )

    claim_date: date = Field(
        alias="claimDate",
    )

    amount: Decimal
    description: str


HistoryItem = PolicyHistoryItem | ClaimHistoryItem