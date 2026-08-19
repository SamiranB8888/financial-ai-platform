from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_metric import FinancialMetric
from app.domain.entities.financial_reasoning_context import (
    FinancialReasoningContext,
)


class FinancialReasoningPromptBuilder:

    def build(self, context: FinancialReasoningContext) -> str:

        metrics = [
            FinancialMetric(result.metric)
            for result in context.analysis_results
        ]

        if len(metrics) == 1:
            return self._build_single_tool_prompt(context, metrics[0])

        return self._build_multi_tool_prompt(context, metrics)

    def _build_single_tool_prompt(
        self,
        context: FinancialReasoningContext,
        metric: FinancialMetric,
    ) -> str:

        analysis_result = context.analysis_results[0]
        formatted_result = context.formatted_results[0]
        source_financial_data = self._format_source_financial_data(
            metric,
            context.financial_data,
        )

        return (
            f"User question: {context.question}\n\n"
            f"Identified financial metric: {metric.value}\n\n"
            f"Source financial data:\n"
            f"{source_financial_data}\n\n"
            f"Deterministic calculation result:\n"
            f"{formatted_result}\n\n"
            f"Structured result:\n"
            f"- metric: {analysis_result.metric}\n"
            f"- value: {analysis_result.value}\n"
            f"- unit: {analysis_result.unit}\n\n"
            "Instructions:\n"
            "- Use only the financial data and calculation results provided above.\n"
            "- Do not invent or estimate any numbers.\n"
            "- Explain the financial result clearly in response to the user's question."
        )

    def _build_multi_tool_prompt(
        self,
        context: FinancialReasoningContext,
        metrics: list[FinancialMetric],
    ) -> str:

        analysis_sections = []

        for index, metric in enumerate(metrics, start=1):
            analysis_result = context.analysis_results[index - 1]
            formatted_result = context.formatted_results[index - 1]
            source_financial_data = self._format_source_financial_data(
                metric,
                context.financial_data,
            )

            analysis_sections.append(
                f"Analysis {index}:\n"
                f"Metric: {metric.value}\n\n"
                f"Source financial data:\n"
                f"{source_financial_data}\n\n"
                f"Deterministic calculation result:\n"
                f"{formatted_result}\n\n"
                f"Structured result:\n"
                f"- metric: {analysis_result.metric}\n"
                f"- value: {analysis_result.value}\n"
                f"- unit: {analysis_result.unit}"
            )

        analyses = "\n\n".join(analysis_sections)

        return (
            f"User question: {context.question}\n\n"
            f"{analyses}\n\n"
            "Instructions:\n"
            "- Use only the financial data and calculation results provided above.\n"
            "- Do not invent or estimate any numbers.\n"
            "- Do not perform new financial calculations.\n"
            "- Explain each financial result clearly.\n"
            "- Address all aspects of the user's question."
        )

    def _format_source_financial_data(
        self,
        metric: FinancialMetric,
        financial_data: FinancialData,
    ) -> str:

        if metric == FinancialMetric.CURRENT_RATIO:
            return (
                f"- current_assets: {financial_data.current_assets}\n"
                f"- current_liabilities: {financial_data.current_liabilities}"
            )

        if metric == FinancialMetric.NET_ASSET_CHANGE:
            return (
                f"- net_assets_beginning: {financial_data.net_assets_beginning}\n"
                f"- net_assets_end: {financial_data.net_assets_end}\n"
                f"- change_in_net_assets: {financial_data.change_in_net_assets}"
            )

        if metric == FinancialMetric.PERCENTAGE_CHANGE:
            return (
                f"- net_assets_beginning: {financial_data.net_assets_beginning}\n"
                f"- net_assets_end: {financial_data.net_assets_end}"
            )

        if metric == FinancialMetric.EXTRAORDINARY_LOSS:
            return (
                f"- extraordinary_loss: {financial_data.extraordinary_loss}"
            )

        raise ValueError(
            f"Unsupported financial metric: {metric.value}"
        )
