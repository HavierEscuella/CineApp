"""Registration and login use cases."""

from app.core.security import TokenService, hash_password, verify_password
from app.domain.enums import Role
from app.domain.errors import (
    AuthenticationError,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)
from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest

# Re-exported so the API layer can type the current user without importing ORM models.
AuthenticatedUser = User


class AuthService:
    def __init__(self, users: UserRepository, tokens: TokenService) -> None:
        self._users = users
        self._tokens = tokens

    def register(self, request: RegisterRequest, role: Role = Role.USER) -> User:
        if self._users.get_by_email(request.email) is not None:
            raise EmailAlreadyRegisteredError(request.email)
        user = User(
            email=request.email.lower(),
            password_hash=hash_password(request.password),
            display_name=request.display_name,
            role=role,
        )
        self._users.add(user)
        self._users.commit()
        return user

    def login(self, request: LoginRequest) -> str:
        user = self._users.get_by_email(request.email)
        if user is None or not verify_password(request.password, user.password_hash):
            raise InvalidCredentialsError()
        return self._tokens.create(user.id, user.role)

    def authenticate(self, token: str) -> User:
        payload = self._tokens.decode(token)
        user = self._users.get(payload.user_id)
        if user is None:
            raise AuthenticationError("User no longer exists")
        return user
