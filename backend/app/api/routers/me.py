"""Current user and viewer profile."""

from fastapi import APIRouter

from app.api.deps import CurrentUser, Services
from app.schemas.user import MeOut, ProfileIn, ProfileOut

router = APIRouter(prefix="/me", tags=["profile"])


@router.get("", summary="Current user with profile")
def get_me(user: CurrentUser) -> MeOut:
    return MeOut.model_validate(user)


@router.put("/profile", summary="Create or update my profile (avatar, country, favourite genres)")
def put_profile(data: ProfileIn, user: CurrentUser, services: Services) -> ProfileOut:
    return ProfileOut.model_validate(services.profiles.save_profile(user, data))
