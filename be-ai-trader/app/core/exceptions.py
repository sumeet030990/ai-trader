import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class AppException(Exception):
    """Base error for the app. Services raise these; handlers turn them into HTTP responses."""

    status_code: int = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class NotFoundException(AppException):
    status_code = status.HTTP_404_NOT_FOUND


class UnauthorizedException(AppException):
    """Not logged in, or the token is missing, expired or invalid."""

    status_code = status.HTTP_401_UNAUTHORIZED


class ForbiddenException(AppException):
    status_code = status.HTTP_403_FORBIDDEN


class ConflictException(AppException):
    status_code = status.HTTP_409_CONFLICT


class ExchangeException(AppException):
    """An exchange call failed. The more specific errors below extend it."""

    status_code = status.HTTP_502_BAD_GATEWAY


class ExchangeUnavailableException(ExchangeException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE


class ExchangeRateLimitException(ExchangeException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE


class ExchangeAuthException(ExchangeException):
    # Not 401: that would tell the web app that the trader is logged out.
    status_code = status.HTTP_400_BAD_REQUEST


class ExchangeNotSupportedException(ExchangeException):
    status_code = status.HTTP_400_BAD_REQUEST


class OrderRejectedException(ExchangeException):
    """The exchange did not accept the order."""

    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT


class OrderOutcomeUnknownException(ExchangeException):
    """The order may or may not exist. Check its status before sending it again."""

    status_code = status.HTTP_504_GATEWAY_TIMEOUT

    def __init__(self, message: str, client_order_id: str) -> None:
        self.client_order_id = client_order_id
        super().__init__(message)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def app_exception_handler(_: Request, exc: AppException) -> JSONResponse:
        headers = {"WWW-Authenticate": "Bearer"} if isinstance(exc, UnauthorizedException) else None
        return JSONResponse(
            status_code=exc.status_code, content={"detail": exc.message}, headers=headers
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error", exc_info=exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"},
        )
