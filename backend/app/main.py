from contextlib import asynccontextmanager

from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from app.core.security import RequestBodyLimitMiddleware

from app.api.routes import (
    health,
    inference,
    models,
    documents,
    observability
)

from app.core.config import get_settings

from app.core.exceptions import (
    register_exception_handlers
)

from app.core.logging import (
    configure_logging,
    get_logger
)


settings = get_settings()

configure_logging()

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info(
        "%s version %s starting",
        settings.APP_NAME,
        settings.APP_VERSION
    )

    logger.info(
        "Environment: %s",
        settings.APP_ENV
    )

    yield

    logger.info(
        "%s shutting down",
        settings.APP_NAME
    )


def create_app() -> FastAPI:

    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,

        description=(
            "Self-Optimizing AI Inference Architecture"
        ),

        lifespan=lifespan,
        debug=False
    )

    application.add_middleware(
        RequestBodyLimitMiddleware
    )

    application.add_middleware(
        CORSMiddleware,

        allow_origins=settings.cors_origins_list,

        allow_credentials=False,

        allow_methods=[
            "GET",
            "POST",
            "OPTIONS"
        ],

        allow_headers=["*"]
    )

    register_exception_handlers(application)

    application.include_router(
        health.router,
        prefix="/api"
    )

    application.include_router(
        inference.router,
        prefix="/api"
    )

    application.include_router(
        models.router,
        prefix="/api"
    )

    application.include_router(
        documents.router,
        prefix="/api"
    )

    application.include_router(
        observability.router,
        prefix="/api"
    )

    @application.get("/", tags=["Root"])
    async def root():

        return {
            "service": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "running",
            "documentation": "/docs",
            "health": "/api/health"
        }

    return application


app = create_app()