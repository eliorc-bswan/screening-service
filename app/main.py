"""FastAPI application factory and startup configuration."""
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.config import settings
from app.middleware.error_handler import register_error_handlers
from app.routers import health, screenings


def create_app() -> FastAPI:
    """Build and configure the FastAPI application instance."""
    _configure_logging()

    app = FastAPI(
        title="Screening Service",
        description="RESTful orchestration layer for screening actions by type",
        version="0.1.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_error_handlers(app)

    app.include_router(health.router)
    app.include_router(screenings.router)

    return app


def _configure_logging() -> None:
    """Set up loguru as the application logger."""
    logger.remove()
    logger.add(
        sys.stderr,
        level=settings.log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    )


app = create_app()
