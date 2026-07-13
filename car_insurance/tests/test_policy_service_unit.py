from unittest.mock import Mock
from uuid import UUID

import pytest

from app.api.schemas.policy_schemas import PolicyCreate
from app.exceptions.policy_exceptions import PolicyOverlapError
from app.services.policy_service import PolicyService


CAR_ID = UUID(
    "33333333-3333-3333-3333-333333333333"
)


def test_create_policy_rejects_overlap_with_mocks():
    car_repository = Mock()
    policy_repository = Mock()

    car_repository.get_car_by_id.return_value = object()

    policy_repository.has_overlapping_policy.return_value = True

    service = PolicyService(
        policy_repository=policy_repository,
        car_repository=car_repository,
    )

    policy_data = PolicyCreate(
        provider="AXA",
        startDate="2025-01-01",
        endDate="2025-12-31",
        paidAmount=1200.00,
    )

    with pytest.raises(PolicyOverlapError):
        service.create_policy(
            car_id=CAR_ID,
            policy_data=policy_data,
        )

    car_repository.get_car_by_id.assert_called_once_with(
        CAR_ID
    )

    policy_repository.has_overlapping_policy.assert_called_once_with(
        car_id=CAR_ID,
        start_date=policy_data.start_date,
        end_date=policy_data.end_date,
    )

    policy_repository.create.assert_not_called()