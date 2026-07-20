from abc import ABC, abstractmethod


class StateStore(ABC):
    """Persistence backend for workspace snapshots."""

    @classmethod
    @abstractmethod
    def exists(cls) -> bool:
        """Returns True if a persisted workspace snapshot exists."""

    @classmethod
    @abstractmethod
    def load(cls) -> dict:
        """Loads and returns the persisted workspace snapshot."""

    @classmethod
    @abstractmethod
    def save(cls, snapshot: dict) -> None:
        """Persists the workspace snapshot."""

    @classmethod
    @abstractmethod
    def delete(cls) -> None:
        """Deletes the persisted workspace snapshot."""