"""Error handling middleware and utilities."""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from datetime import datetime
from typing import Union
import logging

logger = logging.getLogger(__name__)


class RuntimeAPIException(Exception):
    
    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_type: str = "RuntimeError",
        details: dict = None,
    ):
        self.message = message
        self.status_code = status_code
        self.error_type = error_type
        self.details = details or {}
        super().__init__(self.message)


class RuntimeNotInitializedError(RuntimeAPIException):
    
    def __init__(self):
        super().__init__(
            message="Runtime has not been initialized",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_type="RuntimeNotInitializedError",
        )


class RuntimeStateError(RuntimeAPIException):
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
            error_type="RuntimeStateError",
        )


class WorkspaceConfigurationError(RuntimeAPIException):
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_type="WorkspaceConfigurationError",
        )


class SnapshotCorruptedError(RuntimeAPIException):
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_type="SnapshotCorruptedError",
        )


async def runtime_api_exception_handler(request: Request, exc: RuntimeAPIException):
    logger.error(
        f"{exc.error_type}: {exc.message}",
        extra={"status_code": exc.status_code, "details": exc.details},
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_type,
            "message": exc.message,
            "timestamp": datetime.utcnow().isoformat(),
            "details": exc.details if exc.details else None,
        },
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(
        f"Request validation error: {exc}",
        extra={"url": str(request.url)},
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "ValidationError",
            "message": "Request validation failed",
            "timestamp": datetime.utcnow().isoformat(),
            "details": {
                "errors": [
                    {
                        "field": ".".join(str(x) for x in err["loc"]),
                        "message": err["msg"],
                        "type": err["type"],
                    }
                    for err in exc.errors()
                ]
            },
        },
    )
