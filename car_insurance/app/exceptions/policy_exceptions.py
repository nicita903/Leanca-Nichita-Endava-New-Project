from starlette import status

from app.utils.custom_exception import AppException


class PolicyValidationError(AppException):
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="policy_validation_error",
        )