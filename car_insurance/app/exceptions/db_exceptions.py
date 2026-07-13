import logging

from fastapi import FastAPI, Request
from sqlalchemy.exc import (
    DatabaseError,
    IntegrityError,
    OperationalError,
    SQLAlchemyError,
    TimeoutError,
)
from starlette.responses import JSONResponse


logger = logging.getLogger(__name__)


async def integrity_error_handler(
    request: Request,
    exc: IntegrityError,
) -> JSONResponse:
    logger.warning(
        "Database integrity error: method=%s path=%s error=%s",
        request.method,
        request.url.path,
        exc,
    )

    return JSONResponse(
        status_code=409,
        content={
            "error_code": "integrity_error",
            "detail": "The request violates a database rule",
        },
    )


async def timeout_error_handler(
    request: Request,
    exc: TimeoutError,
) -> JSONResponse:
    logger.error(
        "Database timeout: method=%s path=%s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return JSONResponse(
        status_code=504,
        content={
            "error_code": "database_timeout",
            "detail": "The database took too long to respond",
        },
    )


async def operational_error_handler(
    request: Request,
    exc: OperationalError,
) -> JSONResponse:
    logger.error(
        "Database connection error: method=%s path=%s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return JSONResponse(
        status_code=503,
        content={
            "error_code": "database_connection_error",
            "detail": "The database is currently unavailable",
        },
    )


async def database_error_handler(
    request: Request,
    exc: DatabaseError,
) -> JSONResponse:
    logger.error(
        "Database error: method=%s path=%s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return JSONResponse(
        status_code=500,
        content={
            "error_code": "database_error",
            "detail": (
                "The request could not be completed "
                "because of a database error"
            ),
        },
    )


async def sqlalchemy_error_handler(
    request: Request,
    exc: SQLAlchemyError,
) -> JSONResponse:
    logger.error(
        "SQLAlchemy error: method=%s path=%s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )

    return JSONResponse(
        status_code=500,
        content={
            "error_code": "sqlalchemy_error",
            "detail": (
                "The request could not be completed "
                "because of a database error"
            ),
        },
    )


def register_db_exceptions(app: FastAPI) -> None:
    app.add_exception_handler(
        IntegrityError,
        integrity_error_handler,
    )
    app.add_exception_handler(
        TimeoutError,
        timeout_error_handler,
    )
    app.add_exception_handler(
        OperationalError,
        operational_error_handler,
    )
    app.add_exception_handler(
        DatabaseError,
        database_error_handler,
    )
    app.add_exception_handler(
        SQLAlchemyError,
        sqlalchemy_error_handler,
    )