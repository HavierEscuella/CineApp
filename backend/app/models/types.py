"""Reusable column types for ORM models."""

from enum import StrEnum

from sqlalchemy import Enum

ENUM_LENGTH = 20


def enum_type(enum_class: type[StrEnum]) -> Enum:
    # Stored as VARCHAR (not a native PG enum) so migrations stay simple and portable to SQLite.
    return Enum(
        enum_class,
        native_enum=False,
        length=ENUM_LENGTH,
        validate_strings=True,
        values_callable=lambda members: [member.value for member in members],
    )
