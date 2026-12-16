"""Viewer profile use case."""

from app.domain.errors import ValidationError
from app.models import User, UserProfile
from app.repositories.user_repository import UserRepository
from app.schemas.user import ProfileIn


class ProfileService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def save_profile(self, user: User, data: ProfileIn) -> UserProfile:
        genres = self._users.genres_by_ids(data.favorite_genre_ids)
        if len(genres) != len(set(data.favorite_genre_ids)):
            raise ValidationError("Some favourite genres do not exist")
        if user.profile is None:
            user.profile = UserProfile()
        profile = user.profile
        profile.avatar_url = data.avatar_url
        profile.country = data.country
        profile.birth_date = data.birth_date
        profile.preferred_quality = data.preferred_quality
        profile.favorite_genres = genres
        self._users.commit()
        return profile
