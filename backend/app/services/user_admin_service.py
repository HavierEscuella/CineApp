"""Admin use cases for user management."""

from app.domain.enums import Role
from app.domain.errors import BusinessRuleError, NotFoundError
from app.models import User
from app.repositories.user_repository import UserRepository


class UserAdminService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def list_users(self, limit: int, offset: int) -> tuple[list[User], int]:
        return self._users.list_page(limit, offset), self._users.count()

    def change_role(self, admin: User, user_id: int, role: Role) -> User:
        user = self._users.get(user_id)
        if user is None:
            raise NotFoundError("User", user_id)
        if user.id == admin.id and role != Role.ADMIN:
            raise BusinessRuleError("An admin cannot remove the ADMIN role from themselves")
        user.role = role
        self._users.commit()
        return user
