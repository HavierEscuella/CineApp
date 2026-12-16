"""ORM models (one class = one table). Importing this package registers all tables."""

from app.models.catalog import Episode, Genre, Media, Season, media_genres
from app.models.notification import Notification
from app.models.subscription import Payment, Subscription
from app.models.user import User, UserProfile, profile_genres
from app.models.viewing import Favorite, Rating, ViewLog, WatchHistory

__all__ = [
    "Episode",
    "Favorite",
    "Genre",
    "Media",
    "Notification",
    "Payment",
    "Rating",
    "Season",
    "Subscription",
    "User",
    "UserProfile",
    "ViewLog",
    "WatchHistory",
    "media_genres",
    "profile_genres",
]
