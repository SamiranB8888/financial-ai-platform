from dataclasses import dataclass


@dataclass
class FinancialTrendResult:
    metric: str
    prior_value: float
    current_value: float
    absolute_change: float
    percentage_change: float
    unit: str
