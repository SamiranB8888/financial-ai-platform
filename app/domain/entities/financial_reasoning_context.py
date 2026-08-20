from dataclasses import dataclass, field

from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_evidence import FinancialEvidence


@dataclass
class FinancialReasoningContext:
    question: str
    financial_data: FinancialData
    analysis_results: list[FinancialAnalysisResult]
    formatted_results: list[str]
    evidence: list[FinancialEvidence] = field(default_factory=list)
