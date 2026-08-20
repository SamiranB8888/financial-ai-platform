from dataclasses import dataclass


@dataclass(frozen=True)
class FinancialEvidence:
    metric: str
    value: float
    source: str
