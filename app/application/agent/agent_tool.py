from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData


@dataclass
class AgentToolResult:
    analysis_result: FinancialAnalysisResult
    formatted_result: str


class AgentTool(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def execute(self, financial_data: FinancialData) -> AgentToolResult:
        pass
