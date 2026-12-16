"""Application entry point: builds the FastAPI app."""

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.errors import register_error_handlers
from app.api.routers import (
    admin_catalog,
    admin_users,
    auth,
    catalog,
    me,
    notifications,
)
from app.core.config import get_settings

API_PREFIX = "/api"
ROUTERS: list[APIRouter] = [
    auth.router,
    me.router,
    catalog.router,
    notifications.router,
    admin_users.router,
    admin_catalog.router,
]


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="CineApp API",
        description="REST API of an online cinema: catalog, streaming, subscriptions, reports.",
        version="0.1.0",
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
