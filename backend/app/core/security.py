"""Password hashing (bcrypt) and JWT access tokens."""

from dataclasses import dataclass
from datetime import timedelta

import bcrypt
import jwt

from app.core.config import Settings
from app.core.time import utc_now
from app.domain.enums import Role
from app.domain.errors import AuthenticationError


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


@dataclass(frozen=True)
class TokenPayload:
    user_id: int
    role: Role


class TokenService:
    """Issues and validates signed JWT access tokens."""

    def __init__(self, settings: Settings) -> None:
        self._secret = settings.jwt_secret
        self._algorithm = settings.jwt_algorithm
        self._lifetime = timedelta(minutes=settings.jwt_expire_minutes)

    def create(self, user_id: int, role: Role) -> str:
        claims = {"sub": str(user_id), "role": role.value, "exp": utc_now() + self._lifetime}
        return jwt.encode(claims, self._secret, algorithm=self._algorithm)

    def decode(self, token: str) -> TokenPayload:
        try:
            claims = jwt.decode(token, self._secret, algorithms=[self._algorithm])
            return TokenPayload(user_id=int(claims["sub"]), role=Role(claims["role"]))
        except (jwt.PyJWTError, KeyError, ValueError) as error:
            raise AuthenticationError("Invalid or expired token") from error
