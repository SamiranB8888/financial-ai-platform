from dataclasses import dataclass

from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData


@dataclass
class FinancialReasoningContext:
    question: str
    financial_data: FinancialData
    analysis_results: list[FinancialAnalysisResult]
    formatted_results: list[str]
