"""Common repository behavior: holds the session and controls the transaction."""

from sqlalchemy.orm import Session

from app.core.database import Base


class Repository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, entity: Base) -> None:
        self._session.add(entity)
        self._session.flush()

    def delete(self, entity: Base) -> None:
        self._session.delete(entity)
        self._session.flush()

    def flush_changes(self) -> None:
        self._session.flush()

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()
