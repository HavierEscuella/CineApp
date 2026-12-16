"""Application entry point: builds the FastAPI app."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.errors import register_error_handlers
from app.api.routers import (
    admin_catalog,
    admin_users,
    auth,
    catalog,
    engagement,
    me,
    notifications,
    playback,
    reports,
    subscriptions,
)
from app.core.config import get_settings
from app.core.database import SessionLocal
from app.scheduler import SubscriptionScheduler

API_PREFIX = "/api"
ROUTERS: list[APIRouter] = [
    auth.router,
    me.router,
    catalog.router,
    notifications.router,
    admin_users.router,
    admin_catalog.router,
    subscriptions.router,
    playback.router,
    engagement.router,
    reports.router,
]


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    scheduler = (
        SubscriptionScheduler(SessionLocal, settings) if settings.scheduler_enabled else None
    )
    if scheduler is not None:
        scheduler.start()
    yield
    if scheduler is not None:
        scheduler.stop()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="CineApp API",
        description="REST API of an online cinema: catalog, streaming, subscriptions, reports.",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)
    for router in ROUTERS:
        app.include_router(router, prefix=API_PREFIX)

    @app.get(f"{API_PREFIX}/health", tags=["system"], summary="Health check")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
