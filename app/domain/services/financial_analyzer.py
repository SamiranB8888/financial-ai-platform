from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_metrics import FinancialMetrics


class FinancialAnalyzer:

    def analyze(
        self,
        metric: str,
        financial_data: FinancialData,
    ) -> FinancialAnalysisResult:

        financial_metrics = FinancialMetrics(financial_data)

        if metric == "current_ratio":

            result = financial_metrics.current_ratio()

            return FinancialAnalysisResult(
                metric="current_ratio",
                value=result,
                unit="ratio",
            )

        elif metric == "net_asset_change":

            result = financial_metrics.net_asset_change()

            return FinancialAnalysisResult(
                metric="net_asset_change",
                value=result,
                unit="currency",
            )

        elif metric == "percentage_change":

            result = financial_metrics.net_asset_change_percentage()

            return FinancialAnalysisResult(
                metric="percentage_change",
                value=result,
                unit="percent",
            )

        elif metric == "extraordinary_loss":

            return FinancialAnalysisResult(
                metric="extraordinary_loss",
                value=financial_data.extraordinary_loss,
                unit="currency",
            )

        else:
            raise ValueError(
                f"Unsupported financial metric: {metric}"
            )
        
        