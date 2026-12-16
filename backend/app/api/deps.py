"""FastAPI dependencies: DB session, services, current user and role checks."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_session
from app.domain.enums import Role
from app.domain.errors import AuthenticationError
from app.services.auth_service import AuthenticatedUser
from app.services.container import ServiceContainer

bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Iterator[Session]:
    yield from get_session()


def get_services(
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> ServiceContainer:
    return ServiceContainer(db, settings)


Services = Annotated[ServiceContainer, Depends(get_services)]
Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]


def get_optional_user(services: Services, credentials: Credentials) -> AuthenticatedUser | None:
    if credentials is None:
        return None
    try:
        return services.auth.authenticate(credentials.credentials)
    except AuthenticationError:
        return None


def get_current_user(services: Services, credentials: Credentials) -> AuthenticatedUser:
    if credentials is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return services.auth.authenticate(credentials.credentials)


CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]
OptionalUser = Annotated[AuthenticatedUser | None, Depends(get_optional_user)]


def require_admin(user: CurrentUser) -> AuthenticatedUser:
    if user.role != Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin role required")
    return user


AdminUser = Annotated[AuthenticatedUser, Depends(require_admin)]
