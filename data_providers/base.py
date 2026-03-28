from abc import ABC, abstractmethod

class BaseDataProvider(ABC):
    @abstractmethod
    def fetch_data(self) -> str:
        """Fetch integration data and normalize to string format for the LangGraph pipeline."""
        pass
