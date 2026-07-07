from abc import ABC, abstractmethod


class BaseSearchProvider(ABC):
    """Abstract interface for all product search providers."""

    @abstractmethod
    def search(self, query: str) -> dict:
        """Return raw search results."""
        pass