import os
from datetime import date
from decimal import Decimal
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


os.environ.setdefault("POSTGRES_USER", "postgres")
os.environ.setdefault("POSTGRES_PASSWORD", "postgres")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("POSTGRES_DB", "car_insurance")


from app.db.database import get_db
from app.db.models import (
    Base,
    Car,
    Claim,
    InsurancePolicy,
    Owner,
)
from app.main import app
from app.utils.enums.car_category import CarCategory
from app.utils.enums.driver_license_category import (
    DriverLicenseCategory,
)
from app.utils.enums.status import Status


OWNER_ID = UUID("11111111-1111-1111-1111-111111111111")
CAR_ID = UUID("33333333-3333-3333-3333-333333333333")
POLICY_ID = UUID("66666666-6666-6666-6666-666666666666")
CLAIM_ID = UUID("cccccccc-cccc-cccc-cccc-cccccccccccc")


@pytest.fixture()
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={
            "check_same_thread": False,
        },
        poolclass=StaticPool,
    )

    testing_session = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
    )

    Base.metadata.create_all(bind=test_engine)

    with testing_session() as db:
        owner = Owner(
            id=OWNER_ID,
            name="Test Owner",
            birthdate=date(1990, 5, 15),
            year_of_driver_license=2010,
            driver_license_cat=DriverLicenseCategory.B,
            email="test@example.com",
        )

        car = Car(
            id=CAR_ID,
            vin="TESTVIN123",
            make="Dacia",
            model="Logan",
            year_of_manufacture=2020,
            category=CarCategory.EURO6,
            cc=1600,
            power=100,
            owner_id=OWNER_ID,
        )

        policy = InsurancePolicy(
            id=POLICY_ID,
            car_id=CAR_ID,
            provider="Groupama",
            start_date=date(2025, 1, 1),
            end_date=date(2027, 12, 31),
            paid_amount=Decimal("1200.00"),
            status=Status.ACTIVE,
        )

        claim = Claim(
            id=CLAIM_ID,
            car_id=CAR_ID,
            claim_date=date(2025, 3, 10),
            description="Rear bumper damage",
            amount=Decimal("450.00"),
        )

        db.add_all([
            owner,
            car,
            policy,
            claim,
        ])
        db.commit()

    def override_get_db():
        db = testing_session()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()