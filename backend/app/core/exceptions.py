from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.logging import get_logger


logger = get_logger(__name__)


class NeuroRouteError(Exception):

    def __init__(
        self,
        message: str,
        code: str = "NEUROROUTE_ERROR",
        status_code: int = 500
    ):
        self.message = message
        self.code = code
        self.status_code = status_code

        super().__init__(message)


class InvalidRequestError(NeuroRouteError):

    def __init__(self, message: str):
        super().__init__(
            message=message,
            code="INVALID_REQUEST",
            status_code=400
        )


class ProviderError(NeuroRouteError):

    def __init__(self, message: str):
        super().__init__(
            message=message,
            code="PROVIDER_ERROR",
            status_code=502
        )


class BudgetExceededError(NeuroRouteError):

    def __init__(self, message: str):
        super().__init__(
            message=message,
            code="BUDGET_EXCEEDED",
            status_code=422
        )


def error_response(
    status_code: int,
    code: str,
    message: str,
    details=None
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "error": {
                "code": code,
                "message": message,
                "details": details
            }
        }
    )


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(NeuroRouteError)
    async def neuroroute_exception_handler(
        request: Request,
        exc: NeuroRouteError
    ):
        logger.warning(
            "Application error: code=%s path=%s",
            exc.code,
            request.url.path
        )

        return error_response(
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ):
        details = [
            {
                "location": list(error["loc"]),
                "message": error["msg"],
                "type": error["type"]
            }
            for error in exc.errors()
        ]

        return error_response(
            status_code=422,
            code="VALIDATION_ERROR",
            message="Request validation failed",
            details=details
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException
    ):
        return error_response(
            status_code=exc.status_code,
            code=f"HTTP_{exc.status_code}",
            message=str(exc.detail)
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(
        request: Request,
        exc: Exception
    ):
        logger.error(
            "Unexpected error: type=%s path=%s",
            type(exc).__name__,
            request.url.path
        )

        return error_response(
            status_code=500,
            code="INTERNAL_SERVER_ERROR",
            message="An unexpected server error occurred"
        )