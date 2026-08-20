from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_metric import FinancialMetric
from app.domain.entities.financial_reasoning_context import (
    FinancialReasoningContext,
)


class FinancialReasoningPromptBuilder:

    def build(self, context: FinancialReasoningContext) -> str:

        metric_names = [
            result.metric for result in context.analysis_results
        ]

        if len(metric_names) == 1:
            return self._build_single_tool_prompt(context, metric_names[0])

        return self._build_multi_tool_prompt(context, metric_names)

    def _build_single_tool_prompt(
        self,
        context: FinancialReasoningContext,
        metric_name: str,
    ) -> str:

        analysis_result = context.analysis_results[0]
        formatted_result = context.formatted_results[0]
        source_financial_data = self._format_source_financial_data(
            metric_name,
            context.financial_data,
        )
        evidence_section = self._format_evidence_section(context)
        retrieved_section = self._format_retrieved_chunks_section(context)

        return (
            f"User question: {context.question}\n\n"
            f"Identified financial metric: {metric_name}\n\n"
            f"Source financial data:\n"
            f"{source_financial_data}\n\n"
            f"Deterministic calculation result:\n"
            f"{formatted_result}\n\n"
            f"Structured result:\n"
            f"- metric: {analysis_result.metric}\n"
            f"- value: {analysis_result.value}\n"
            f"- unit: {analysis_result.unit}\n\n"
            f"{evidence_section}"
            f"{retrieved_section}"
            f"{self._format_single_tool_instructions()}"
        )

    def _build_multi_tool_prompt(
        self,
        context: FinancialReasoningContext,
        metric_names: list[str],
    ) -> str:

        analysis_sections = []

        for index, metric_name in enumerate(metric_names, start=1):
            analysis_result = context.analysis_results[index - 1]
            formatted_result = context.formatted_results[index - 1]
            source_financial_data = self._format_source_financial_data(
                metric_name,
                context.financial_data,
            )

            analysis_sections.append(
                f"Analysis {index}:\n"
                f"Metric: {metric_name}\n\n"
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
        evidence_section = self._format_evidence_section(context)
        retrieved_section = self._format_retrieved_chunks_section(context)

        return (
            f"User question: {context.question}\n\n"
            f"{analyses}\n\n"
            f"{evidence_section}"
            f"{retrieved_section}"
            f"{self._format_multi_tool_instructions()}"
        )

    def _format_evidence_section(
        self,
        context: FinancialReasoningContext,
    ) -> str:

        if not context.evidence:
            return ""

        evidence_lines = [
            (
                f"- {item.metric} = {item.value} "
                f"(source: {item.source})"
            )
            for item in context.evidence
        ]

        return (
            "Evidence / Source Facts:\n\n"
            f"{chr(10).join(evidence_lines)}\n\n"
        )

    def _format_retrieved_chunks_section(
        self,
        context: FinancialReasoningContext,
    ) -> str:

        if not context.retrieved_chunks:
            return ""

        excerpt_lines = []

        for chunk in context.retrieved_chunks:
            excerpt_lines.append(
                f"- chunk_id: {chunk.chunk_id} | page: {chunk.page_number} | "
                f"similarity: {chunk.similarity}\n"
                f"  {chunk.text}"
            )

        return (
            "Retrieved Document Excerpts:\n\n"
            f"{chr(10).join(excerpt_lines)}\n\n"
        )

    def _format_single_tool_instructions(self) -> str:

        return (
            "Instructions:\n"
            "- Use only the financial data and calculation results "
            "provided above.\n"
            "- Use only the provided financial facts, deterministic "
            "analysis results, and evidence.\n"
            "- Do not invent or estimate any numbers.\n"
            "- Do not invent financial values.\n"
            "- Do not estimate missing values.\n"
            "- Do not introduce unsupported financial claims.\n"
            "- Treat the provided evidence/source information as the "
            "supporting basis for financial facts.\n"
            "- Use retrieved document excerpts as supplementary context when "
            "relevant.\n"
            "- Financial numbers must still come from deterministic analysis "
            "results and evidence.\n"
            "- Do not invent document content beyond the retrieved excerpts "
            "shown above.\n"
            "- Explain the financial result clearly in response to the "
            "user's question."
        )

    def _format_multi_tool_instructions(self) -> str:

        return (
            "Instructions:\n"
            "- Use only the financial data and calculation results "
            "provided above.\n"
            "- Use only the provided financial facts, deterministic "
            "analysis results, and evidence.\n"
            "- Do not invent or estimate any numbers.\n"
            "- Do not invent financial values.\n"
            "- Do not estimate missing values.\n"
            "- Do not perform new financial calculations.\n"
            "- Do not introduce unsupported financial claims.\n"
            "- Treat the provided evidence/source information as the "
            "supporting basis for financial facts.\n"
            "- Use retrieved document excerpts as supplementary context when "
            "relevant.\n"
            "- Financial numbers must still come from deterministic analysis "
            "results and evidence.\n"
            "- Do not invent document content beyond the retrieved excerpts "
            "shown above.\n"
            "- Explain each financial result clearly.\n"
            "- Address all aspects of the user's question."
        )

    def _format_source_financial_data(
        self,
        metric_name: str,
        financial_data: FinancialData,
    ) -> str:

        if metric_name == FinancialMetric.CURRENT_RATIO.value:
            return (
                f"- current_assets: {financial_data.current_assets}\n"
                f"- current_liabilities: {financial_data.current_liabilities}"
            )

        if metric_name in (
            FinancialMetric.NET_ASSET_CHANGE.value,
            "net_assets_trend",
        ):
            return (
                f"- net_assets_beginning: {financial_data.net_assets_beginning}\n"
                f"- net_assets_end: {financial_data.net_assets_end}\n"
                f"- change_in_net_assets: {financial_data.change_in_net_assets}"
            )

        if metric_name == FinancialMetric.PERCENTAGE_CHANGE.value:
            return (
                f"- net_assets_beginning: {financial_data.net_assets_beginning}\n"
                f"- net_assets_end: {financial_data.net_assets_end}"
            )

        if metric_name == FinancialMetric.EXTRAORDINARY_LOSS.value:
            return (
                f"- extraordinary_loss: {financial_data.extraordinary_loss}"
            )

        raise ValueError(
            f"Unsupported financial metric: {metric_name}"
        )
