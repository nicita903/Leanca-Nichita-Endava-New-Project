from datetime import date
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.exceptions.car_exceptions import CarNotFoundError
from app.exceptions.policy_exceptions import (
    InsuranceValidityDateError,
)
from app.services.validity_service import ValidityService


CAR_ID = UUID(
    "33333333-3333-3333-3333-333333333333"
)


def create_service():
    car_repository = Mock()
    policy_repository = Mock()

    service = ValidityService(
        car_repository=car_repository,
        policy_repository=policy_repository,
    )

    return service, car_repository, policy_repository


def test_insurance_validity_returns_true_with_mocks():
    service, car_repository, policy_repository = (
        create_service()
    )

    requested_date = date(2025, 6, 1)

    car_repository.get_car_by_id.return_value = object()
    policy_repository.has_valid_policy.return_value = True

    result = service.check_insurance_validity(
        car_id=CAR_ID,
        requested_date=requested_date,
    )

    assert result.car_id == CAR_ID
    assert result.date == requested_date
    assert result.valid is True

    policy_repository.has_valid_policy.assert_called_once_with(
        car_id=CAR_ID,
        on_date=requested_date,
    )


def test_insurance_validity_returns_false_with_mocks():
    service, car_repository, policy_repository = (
        create_service()
    )

    requested_date = date(2022, 6, 1)

    car_repository.get_car_by_id.return_value = object()
    policy_repository.has_valid_policy.return_value = False

    result = service.check_insurance_validity(
        car_id=CAR_ID,
        requested_date=requested_date,
    )

    assert result.valid is False


def test_insurance_validity_rejects_missing_car_with_mocks():
    service, car_repository, policy_repository = (
        create_service()
    )

    car_repository.get_car_by_id.return_value = None

    with pytest.raises(CarNotFoundError):
        service.check_insurance_validity(
            car_id=CAR_ID,
            requested_date=date(2025, 6, 1),
        )

    policy_repository.has_valid_policy.assert_not_called()


def test_insurance_validity_rejects_invalid_date_with_mocks():
    service, car_repository, policy_repository = (
        create_service()
    )

    with pytest.raises(InsuranceValidityDateError):
        service.check_insurance_validity(
            car_id=CAR_ID,
            requested_date=date(1800, 6, 1),
        )

    car_repository.get_car_by_id.assert_not_called()
    policy_repository.has_valid_policy.assert_not_called()