from datetime import date
from decimal import Decimal
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.api.schemas.claim_schemas import ClaimCreate
from app.exceptions.car_exceptions import CarNotFoundError
from app.services.claim_service import ClaimService


CAR_ID = UUID(
    "33333333-3333-3333-3333-333333333333"
)


def test_create_claim_successfully_with_mocks():
    car_repository = Mock()
    claim_repository = Mock()

    car_repository.get_car_by_id.return_value = object()

    claim_repository.create.side_effect = (
        lambda claim: claim
    )

    service = ClaimService(
        claim_repository=claim_repository,
        car_repository=car_repository,
    )

    claim_data = ClaimCreate(
        claimDate="2025-03-10",
        description="Rear bumper damage",
        amount=450.00,
    )

    result = service.create_claim(
        car_id=CAR_ID,
        claim_data=claim_data,
    )

    assert result.car_id == CAR_ID
    assert result.claim_date == date(2025, 3, 10)
    assert result.description == "Rear bumper damage"
    assert result.amount == Decimal("450.0")

    car_repository.get_car_by_id.assert_called_once_with(
        CAR_ID
    )

    claim_repository.create.assert_called_once()


def test_create_claim_rejects_missing_car_with_mocks():
    car_repository = Mock()
    claim_repository = Mock()

    car_repository.get_car_by_id.return_value = None

    service = ClaimService(
        claim_repository=claim_repository,
        car_repository=car_repository,
    )

    claim_data = ClaimCreate(
        claimDate="2025-03-10",
        description="Rear bumper damage",
        amount=450.00,
    )

    with pytest.raises(CarNotFoundError):
        service.create_claim(
            car_id=CAR_ID,
            claim_data=claim_data,
        )

    car_repository.get_car_by_id.assert_called_once_with(
        CAR_ID
    )

    claim_repository.create.assert_not_called()