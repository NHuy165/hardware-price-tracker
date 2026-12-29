from fastapi import Request, status
from fastapi.responses import JSONResponse

from backend.src.exceptions.app_exception import AppException
from backend.src.exceptions.exception_handling.exception_status_map import (
    EXCEPTION_STATUS_MAP,
)


async def app_exceptions_handler(request: Request, exc: AppException) -> JSONResponse:
    status_code = EXCEPTION_STATUS_MAP.get(
        type(exc), status.HTTP_500_INTERNAL_SERVER_ERROR
    )

    return JSONResponse(
        status_code=status_code,
        content={
            "error": type(exc).__name__,
            "message": str(exc),
        },
    )
