class AppException(Exception):
    """Base application exception that maps to an HTTP error response."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(message)


class NotFoundException(AppException):
    """Raised when a requested resource does not exist."""

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(status_code=404, message=message)


class ValidationException(AppException):
    """Raised when request data fails business-level validation."""

    def __init__(self, message: str = "Validation error") -> None:
        super().__init__(status_code=422, message=message)


class UnauthorizedException(AppException):
    """Raised when authentication is missing or invalid."""

    def __init__(self, message: str = "Unauthorized") -> None:
        super().__init__(status_code=401, message=message)
