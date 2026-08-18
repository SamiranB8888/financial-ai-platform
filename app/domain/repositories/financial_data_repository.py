from abc import ABC, abstractmethod

from app.domain.entities.financial_data import FinancialData


class FinancialDataRepository(ABC):

    @abstractmethod
    def get_financial_data(self) -> FinancialData:
        """Return the financial data used by the application."""
        pass

    @abstractmethod
    def save_financial_data(self, data: FinancialData) -> None:
        """Replace the financial data used by the application."""
        pass

    