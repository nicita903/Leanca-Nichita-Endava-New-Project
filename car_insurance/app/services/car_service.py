import logging
from uuid import UUID

from app.api.schemas.car_schemas import CarCreate, CarResponse
from app.api.schemas.pagination_schemas import PaginatedResponse
from app.db.models import Car
from app.exceptions.car_exceptions import (
    CarNotFoundError,
    CarVinAlreadyExistsError,
)
from app.repositories.car_repository.base import CarRepository
from app.repositories.owner_repository.base import OwnerRepository
from app.utils.enums.car_category import CarCategory


logger = logging.getLogger(__name__)


class CarService:
    def __init__(
        self,
        repository: CarRepository,
        owner_repository: OwnerRepository,
    ):
        self.repository = repository
        self.owner_repository = owner_repository

    def get_categories(self) -> list[str]:
        return [
            category.value
            for category in CarCategory
        ]

    def get_cars(
        self,
        page: int = 1,
        per_page: int = 50,
        make: str | None = None,
        model: str | None = None,
        category: CarCategory | None = None,
        owner_id: UUID | None = None,
    ) -> PaginatedResponse[CarResponse]:
        logger.info(
            "Getting cars: page=%s per_page=%s "
            "make=%s model=%s category=%s owner_id=%s",
            page,
            per_page,
            make,
            model,
            category,
            owner_id,
        )

        return self.repository.get_cars(
            page=page,
            per_page=per_page,
            make=make,
            model=model,
            category=category,
            owner_id=owner_id,
        )

    def create_car(self, request: CarCreate) -> Car:
        logger.info(
            "Creating car: vin=%s owner_id=%s",
            request.vin,
            request.owner_id,
        )

        existing_car = self.repository.get_by_vin(request.vin)

        if existing_car:
            logger.warning(
                "Car creation rejected because VIN already exists: vin=%s",
                request.vin,
            )
            raise CarVinAlreadyExistsError(request.vin)

        owner = self.owner_repository.get_by_id(
            request.owner_id,
        )

        car = Car(
            vin=request.vin,
            make=request.make,
            model=request.model,
            year_of_manufacture=request.year_of_manufacture,
            power=request.power,
            cc=request.cc,
            category=request.category,
            owner=owner,
        )

        created_car = self.repository.create_car(car)

        logger.info(
            "Car created successfully: car_id=%s vin=%s",
            created_car.id,
            created_car.vin,
        )

        return created_car

    def get_car_by_id(self, car_id: UUID) -> Car:
        logger.info(
            "Getting car: car_id=%s",
            car_id,
        )

        car = self.repository.get_car_by_id(car_id)

        if car is None:
            logger.warning(
                "Car not found: car_id=%s",
                car_id,
            )
            raise CarNotFoundError(car_id)

        return car

    def delete_car(self, car_id: UUID) -> None:
        logger.info(
            "Deleting car: car_id=%s",
            car_id,
        )

        car = self.repository.get_car_by_id(car_id)

        if car is None:
            logger.warning(
                "Car deletion failed because car was not found: car_id=%s",
                car_id,
            )
            raise CarNotFoundError(car_id)

        self.repository.delete_car(car)

        logger.info(
            "Car deleted successfully: car_id=%s",
            car_id,
        )