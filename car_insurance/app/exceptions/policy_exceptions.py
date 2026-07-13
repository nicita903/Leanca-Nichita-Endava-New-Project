from starlette import status
from uuid import UUID

from app.utils.custom_exception import AppException


class PolicyOverlapError(AppException):
    def __init__(self):
        super().__init__(
            message=(
                "An insurance policy already exists for this car "
                "in the selected date range"
            ),
            status_code=status.HTTP_409_CONFLICT,
            error_code="policy_overlap",
        )

class ActivePolicyNotFoundError(AppException):
    def __init__(self, car_id: UUID):
        super().__init__(
            message=(
                f"No active insurance policy was found "
                f"for car {car_id}"
            ),
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="active_policy_not_found",
        )

class InsuranceValidityDateError(AppException):
    def __init__(self):
        super().__init__(
            message=(
                "Insurance validity date year must "
                "be between 1900 and 2100"
            ),
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            error_code="insurance_validity_date_invalid",
        )