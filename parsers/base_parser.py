import pandas as pd
from abc import ABC, abstractmethod

class BaseParser(ABC):
    """Abstract base for all parsers."""
    @abstractmethod
    def can_handle(self, file_name: str, file_type: str) -> bool:
        """Return True if this parser can handle the file."""
        
    @abstractmethod
    def parse(self, file_path: str) -> pd.DataFrame:
        """Return a dataframe with raw transactions (date, description, amount, balance)."""
