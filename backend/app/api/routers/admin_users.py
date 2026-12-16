"""Admin: user list and role management."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import AdminUser, Services
from app.schemas.common import Page, PageParams
from app.schemas.user import RoleUpdate, UserOut

router = APIRouter(prefix="/admin/users", tags=["admin"])


@router.get("", summary="List users (paginated)")
def list_users(
    _admin: AdminUser, services: Services, page: Annotated[PageParams, Depends()]
) -> Page[UserOut]:
    users, total = services.user_admin.list_users(page.limit, page.offset)
    return Page(items=[UserOut.model_validate(user) for user in users], total=total)


@router.patch("/{user_id}/role", summary="Change a user's role")
def change_role(user_id: int, data: RoleUpdate, admin: AdminUser, services: Services) -> UserOut:
    return UserOut.model_validate(services.user_admin.change_role(admin, user_id, data.role))
