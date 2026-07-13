from unittest.mock import Mock
from uuid import UUID

import pytest

from datetime import date

from app.db.models import Owner
from app.utils.enums.driver_license_category import (
    DriverLicenseCategory,
)
from app.api.schemas.car_schemas import CarCreate
from app.exceptions.car_exceptions import (
    CarNotFoundError,
    CarVinAlreadyExistsError,
)
from app.services.car_service import CarService


CAR_ID = UUID(
    "33333333-3333-3333-3333-333333333333"
)
OWNER_ID = UUID(
    "11111111-1111-1111-1111-111111111111"
)


def create_service():
    car_repository = Mock()
    owner_repository = Mock()

    service = CarService(
        repository=car_repository,
        owner_repository=owner_repository,
    )

    return service, car_repository, owner_repository


def create_car_data():
    return CarCreate(
        vin="MOCKVIN123",
        make="Toyota",
        model="Corolla",
        yearOfManufacture=2022,
        ownerId=OWNER_ID,
        power=150,
        cc=1800,
        category="EURO6",
    )


def test_get_car_categories():
    service, _, _ = create_service()

    categories = service.get_categories()

    assert "EURO6" in categories
    assert "HYBRID" in categories
    assert "ELECTRIC" in categories


def test_create_car_successfully_with_mocks():
    service, car_repository, owner_repository = (
        create_service()
    )

    owner = Owner(
        id=OWNER_ID,
        name="Test Owner",
        birthdate=date(1990, 5, 15),
        year_of_driver_license=2010,
        driver_license_cat=DriverLicenseCategory.B,
        email="owner@example.com",
    )

    car_repository.get_by_vin.return_value = None
    owner_repository.get_by_id.return_value = owner
    car_repository.create_car.side_effect = (
        lambda car: car
    )

    result = service.create_car(create_car_data())

    assert result.vin == "MOCKVIN123"
    assert result.make == "Toyota"
    assert result.owner == owner

    car_repository.create_car.assert_called_once()


def test_create_car_rejects_duplicate_vin_with_mocks():
    service, car_repository, owner_repository = (
        create_service()
    )

    car_repository.get_by_vin.return_value = Mock()

    with pytest.raises(CarVinAlreadyExistsError):
        service.create_car(create_car_data())

    owner_repository.get_by_id.assert_not_called()
    car_repository.create_car.assert_not_called()


def test_get_missing_car_with_mocks():
    service, car_repository, _ = create_service()

    car_repository.get_car_by_id.return_value = None

    with pytest.raises(CarNotFoundError):
        service.get_car_by_id(CAR_ID)


def test_delete_car_successfully_with_mocks():
    service, car_repository, _ = create_service()

    car = Mock()
    car_repository.get_car_by_id.return_value = car

    service.delete_car(CAR_ID)

    car_repository.delete_car.assert_called_once_with(car)