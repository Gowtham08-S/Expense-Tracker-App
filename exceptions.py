"""Custom exceptions so every failure has a clear, handled meaning."""


class AppError(Exception):
    """Base class for expected application errors."""
    status = 500
    message = "Something went wrong."

    def __init__(self, message=None):
        super().__init__(message or self.message)
        self.message = message or self.message


class ValidationError(AppError):
    """Raised when user input is invalid. `errors` maps field -> message."""
    status = 422
    message = "Please fix the highlighted fields."

    def __init__(self, errors):
        super().__init__(self.message)
        self.errors = errors


class NotFoundError(AppError):
    status = 404
    message = "That item does not exist."
