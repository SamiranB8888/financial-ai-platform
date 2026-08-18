from app.domain.entities.financial_analysis_result import FinancialAnalysisResult


class FinancialResultFormatter:

    def format(self, result: FinancialAnalysisResult) -> str:

        if result.metric == "current_ratio":
            return f"Current ratio: {result.value:.2f}"

        if result.metric == "net_asset_change":
            return f"Net asset change: {result.value:.2f}"

        if result.metric == "percentage_change":
            return f"Percentage change: {result.value:.2f}%"

        if result.metric == "extraordinary_loss":
            return f"Extraordinary loss: {result.value:.2f}"

        raise ValueError(
            f"Unsupported financial metric: {result.metric}"
        )

    