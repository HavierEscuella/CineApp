"""Favourites, ratings and recommendation schemas."""

from pydantic import BaseModel, Field

from app.schemas.catalog import MediaCard

MIN_SCORE = 1
MAX_SCORE = 10


class RatingIn(BaseModel):
    score: int = Field(ge=MIN_SCORE, le=MAX_SCORE)


class RatingOut(BaseModel):
    my_rating: int | None
    user_rating: float | None
    votes: int


class RecommendationOut(BaseModel):
    media: MediaCard
    score: float
    strategy: str = Field(description="Which Strategy produced the score")
