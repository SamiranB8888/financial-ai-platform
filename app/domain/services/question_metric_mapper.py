from app.domain.entities.financial_metric import FinancialMetric


class QuestionMetricMapper:

    def map(self, question: str) -> FinancialMetric:

        question = question.lower()

        if "current ratio" in question:
            return FinancialMetric.CURRENT_RATIO

        if "net asset change" in question:
            return FinancialMetric.NET_ASSET_CHANGE

        if "percentage change" in question:
            return FinancialMetric.PERCENTAGE_CHANGE

        if "extraordinary loss" in question:
            return FinancialMetric.EXTRAORDINARY_LOSS

        raise ValueError(
            f"Unable to identify financial metric from question: {question}"
        )