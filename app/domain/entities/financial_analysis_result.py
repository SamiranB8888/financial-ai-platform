from dataclasses import dataclass


@dataclass
class FinancialAnalysisResult:
    metric: str
    value: float
    unit: str