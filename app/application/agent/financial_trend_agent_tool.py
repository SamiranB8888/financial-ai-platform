from app.application.agent.agent_tool import AgentTool, AgentToolResult
from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_trend_analyzer import FinancialTrendAnalyzer
from app.domain.services.financial_trend_result_formatter import (
    FinancialTrendResultFormatter,
)


class AnalyzeFinancialTrendTool(AgentTool):

    def __init__(
        self,
        trend_analyzer: FinancialTrendAnalyzer,
        trend_formatter: FinancialTrendResultFormatter,
        metric: str = "net_assets",
    ):
        self._trend_analyzer = trend_analyzer
        self._trend_formatter = trend_formatter
        self._metric = metric

    @property
    def name(self) -> str:
        return "analyze_financial_trend"

    @property
    def description(self) -> str:
        return (
            "Analyze the trend and change of net assets over the available "
            "period, including prior value, current value, absolute change, "
            "and percentage change."
        )

    def execute(self, financial_data: FinancialData) -> AgentToolResult:

        trend_result = self._trend_analyzer.analyze(
            self._metric,
            financial_data,
        )

        formatted_result = self._trend_formatter.format(trend_result)

        analysis_result = FinancialAnalysisResult(
            metric=f"{trend_result.metric}_trend",
            value=trend_result.percentage_change,
            unit="percent",
        )

        return AgentToolResult(
            analysis_result=analysis_result,
            formatted_result=formatted_result,
        )
