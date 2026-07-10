from starlette import status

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