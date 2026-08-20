from dataclasses import dataclass, field

from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_evidence import FinancialEvidence
from app.domain.entities.retrieved_chunk import RetrievedChunk


@dataclass
class FinancialReasoningContext:
    question: str
    financial_data: FinancialData
    analysis_results: list[FinancialAnalysisResult]
    formatted_results: list[str]
    evidence: list[FinancialEvidence] = field(default_factory=list)
    retrieved_chunks: list[RetrievedChunk] = field(default_factory=list)
