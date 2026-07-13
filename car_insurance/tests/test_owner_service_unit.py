from datetime import date
from unittest.mock import Mock
from uuid import UUID

import pytest

from app.api.schemas.owner_schemas import (
    OwnerCreate,
    OwnerUpdate,
)
from app.exceptions.owner_exceptions import (
    OwnerEmailAlreadyExistsError,
)
from app.services.owner_service import OwnerService


OWNER_ID = UUID(
    "11111111-1111-1111-1111-111111111111"
)
OTHER_OWNER_ID = UUID(
    "22222222-2222-2222-2222-222222222222"
)


def create_owner_data():
    return OwnerCreate(
        name="Test Owner",
        birthdate=date(1990, 5, 15),
        year_of_driver_license=2010,
        driver_license_cat="B",
        email="new@example.com",
    )


def test_get_owners_with_mock():
    repository = Mock()
    expected_result = Mock()

    repository.get_owners.return_value = expected_result

    service = OwnerService(repository)

    result = service.get_owners()

    assert result == expected_result

    repository.get_owners.assert_called_once_with(
        page=1,
        per_page=50,
        category=None,
        email=None,
    )


def test_create_owner_successfully_with_mock():
    repository = Mock()

    repository.get_by_email.return_value = None
    repository.create.side_effect = lambda owner: owner

    service = OwnerService(repository)

    result = service.create_owner(
        create_owner_data()
    )

    assert result.name == "Test Owner"
    assert result.email == "new@example.com"

    repository.create.assert_called_once()


def test_create_owner_rejects_duplicate_email_with_mock():
    repository = Mock()

    repository.get_by_email.return_value = Mock()

    service = OwnerService(repository)

    with pytest.raises(OwnerEmailAlreadyExistsError):
        service.create_owner(
            create_owner_data()
        )

    repository.create.assert_not_called()


def test_patch_owner_rejects_used_email_with_mock():
    repository = Mock()

    owner = Mock()
    owner.id = OWNER_ID

    existing_owner = Mock()
    existing_owner.id = OTHER_OWNER_ID

    repository.get_by_id.return_value = owner
    repository.get_by_email.return_value = existing_owner

    service = OwnerService(repository)

    request = OwnerUpdate(
        email="used@example.com",
    )

    with pytest.raises(OwnerEmailAlreadyExistsError):
        service.patch_owner(
            owner_id=OWNER_ID,
            request=request,
        )

    repository.update.assert_not_called()


def test_delete_owner_with_mock():
    repository = Mock()
    owner = Mock()

    repository.get_by_id.return_value = owner

    service = OwnerService(repository)

    service.delete_owner(OWNER_ID)

    repository.delete_owner.assert_called_once_with(owner)