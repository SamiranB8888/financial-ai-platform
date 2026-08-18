from abc import ABC, abstractmethod

from app.domain.entities.financial_statement import FinancialStatement


class DocumentParser(ABC):

    @abstractmethod
    def parse(self, content: bytes) -> FinancialStatement:
        pass
