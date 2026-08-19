from app.domain.entities.financial_trend_result import FinancialTrendResult


class FinancialTrendResultFormatter:

    def format(self, result: FinancialTrendResult) -> str:

        return (
            f"Financial trend ({result.metric}): "
            f"prior value {result.prior_value:.2f}, "
            f"current value {result.current_value:.2f}, "
            f"absolute change {result.absolute_change:.2f}, "
            f"percentage change {result.percentage_change:.2f}%"
        )
