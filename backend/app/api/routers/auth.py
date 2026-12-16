"""Registration and login."""

from fastapi import APIRouter, status

from app.api.deps import Services
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.common import ErrorResponse
from app.schemas.user import UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    responses={409: {"model": ErrorResponse, "description": "Email already registered"}},
)
def register(request: RegisterRequest, services: Services) -> UserOut:
    return UserOut.model_validate(services.auth.register(request))


@router.post(
    "/login",
    summary="Log in and receive a JWT access token",
    responses={401: {"model": ErrorResponse, "description": "Wrong email or password"}},
)
def login(request: LoginRequest, services: Services) -> TokenResponse:
    return TokenResponse(access_token=services.auth.login(request))
