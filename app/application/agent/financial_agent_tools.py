from app.application.agent.agent_tool import AgentTool, AgentToolResult
from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)


class _FinancialAnalysisTool(AgentTool):

    def __init__(
        self,
        name: str,
        description: str,
        metric: str,
        analyzer: FinancialAnalyzer,
        formatter: FinancialResultFormatter,
    ):
        self._name = name
        self._description = description
        self._metric = metric
        self._analyzer = analyzer
        self._formatter = formatter

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    def execute(self, financial_data: FinancialData) -> AgentToolResult:

        analysis_result = self._analyzer.analyze(
            self._metric,
            financial_data,
        )

        formatted_result = self._formatter.format(analysis_result)

        return AgentToolResult(
            analysis_result=analysis_result,
            formatted_result=formatted_result,
        )


class AnalyzeCurrentRatioTool(_FinancialAnalysisTool):

    def __init__(
        self,
        analyzer: FinancialAnalyzer,
        formatter: FinancialResultFormatter,
    ):
        super().__init__(
            name="analyze_current_ratio",
            description=(
                "Analyze the current ratio using current assets and "
                "current liabilities."
            ),
            metric="current_ratio",
            analyzer=analyzer,
            formatter=formatter,
        )


class AnalyzeNetAssetChangeTool(_FinancialAnalysisTool):

    def __init__(
        self,
        analyzer: FinancialAnalyzer,
        formatter: FinancialResultFormatter,
    ):
        super().__init__(
            name="analyze_net_asset_change",
            description=(
                "Analyze the change in net assets between the beginning "
                "and end of the period."
            ),
            metric="net_asset_change",
            analyzer=analyzer,
            formatter=formatter,
        )


class AnalyzePercentageChangeTool(_FinancialAnalysisTool):

    def __init__(
        self,
        analyzer: FinancialAnalyzer,
        formatter: FinancialResultFormatter,
    ):
        super().__init__(
            name="analyze_percentage_change",
            description=(
                "Analyze the percentage change in net assets over the "
                "period."
            ),
            metric="percentage_change",
            analyzer=analyzer,
            formatter=formatter,
        )


class AnalyzeExtraordinaryLossTool(_FinancialAnalysisTool):

    def __init__(
        self,
        analyzer: FinancialAnalyzer,
        formatter: FinancialResultFormatter,
    ):
        super().__init__(
            name="analyze_extraordinary_loss",
            description="Analyze the extraordinary loss from financial data.",
            metric="extraordinary_loss",
            analyzer=analyzer,
            formatter=formatter,
        )
