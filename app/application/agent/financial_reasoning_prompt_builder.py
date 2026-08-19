from app.domain.entities.financial_reasoning_context import (
    FinancialReasoningContext,
)
from app.domain.entities.financial_metric import FinancialMetric


class FinancialReasoningPromptBuilder:

    def build(self, context: FinancialReasoningContext) -> str:

        source_financial_data = self._format_source_financial_data(context)

        return (
            f"User question: {context.question}\n\n"
            f"Identified financial metric: {context.metric.value}\n\n"
            f"Source financial data:\n"
            f"{source_financial_data}\n\n"
            f"Deterministic calculation result:\n"
            f"{context.formatted_result}\n\n"
            f"Structured result:\n"
            f"- metric: {context.analysis_result.metric}\n"
            f"- value: {context.analysis_result.value}\n"
            f"- unit: {context.analysis_result.unit}\n\n"
            "Instructions:\n"
            "- Use only the financial data and calculation results provided above.\n"
            "- Do not invent or estimate any numbers.\n"
            "- Explain the financial result clearly in response to the user's question."
        )

    def _format_source_financial_data(
        self,
        context: FinancialReasoningContext,
    ) -> str:

        financial_data = context.financial_data

        if context.metric == FinancialMetric.CURRENT_RATIO:
            return (
                f"- current_assets: {financial_data.current_assets}\n"
                f"- current_liabilities: {financial_data.current_liabilities}"
            )

        if context.metric == FinancialMetric.NET_ASSET_CHANGE:
            return (
                f"- net_assets_beginning: {financial_data.net_assets_beginning}\n"
                f"- net_assets_end: {financial_data.net_assets_end}\n"
                f"- change_in_net_assets: {financial_data.change_in_net_assets}"
            )

        if context.metric == FinancialMetric.PERCENTAGE_CHANGE:
            return (
                f"- net_assets_beginning: {financial_data.net_assets_beginning}\n"
                f"- net_assets_end: {financial_data.net_assets_end}"
            )

        if context.metric == FinancialMetric.EXTRAORDINARY_LOSS:
            return (
                f"- extraordinary_loss: {financial_data.extraordinary_loss}"
            )

        raise ValueError(
            f"Unsupported financial metric: {context.metric.value}"
        )
