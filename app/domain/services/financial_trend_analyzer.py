from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_trend_result import FinancialTrendResult
from app.domain.services.financial_calculator import FinancialCalculator


class FinancialTrendAnalyzer:

    def __init__(self, calculator: FinancialCalculator | None = None):
        self._calculator = calculator or FinancialCalculator()

    def analyze(
        self,
        metric: str,
        financial_data: FinancialData,
    ) -> FinancialTrendResult:

        if metric == "net_assets":
            return self._analyze_net_assets_year_over_year(financial_data)

        raise ValueError(
            f"Unsupported financial trend metric: {metric}"
        )

    def _analyze_net_assets_year_over_year(
        self,
        financial_data: FinancialData,
    ) -> FinancialTrendResult:

        prior_value = financial_data.net_assets_beginning
        current_value = financial_data.net_assets_end

        absolute_change = self._calculator.calculate_net_asset_change(
            prior_value,
            current_value,
        )
        percentage_change = self._calculator.calculate_percentage_change(
            prior_value,
            current_value,
        )

        return FinancialTrendResult(
            metric="net_assets",
            prior_value=prior_value,
            current_value=current_value,
            absolute_change=absolute_change,
            percentage_change=percentage_change,
            unit="currency",
        )
