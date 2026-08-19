from dataclasses import dataclass

from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_metric import FinancialMetric


@dataclass
class FinancialReasoningContext:
    question: str
    metric: FinancialMetric
    financial_data: FinancialData
    analysis_result: FinancialAnalysisResult
    formatted_result: str
