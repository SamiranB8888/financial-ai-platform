from app.application.agent.financial_trend_agent_tool import (
    AnalyzeFinancialTrendTool,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_trend_result import FinancialTrendResult
from app.domain.services.financial_trend_analyzer import FinancialTrendAnalyzer
from app.domain.services.financial_trend_result_formatter import (
    FinancialTrendResultFormatter,
)


def create_financial_data() -> FinancialData:
    return FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=-3126,
    )


class SpyFinancialTrendAnalyzer(FinancialTrendAnalyzer):

    def __init__(self):
        super().__init__()
        self.last_metric = None
        self.last_financial_data = None

    def analyze(self, metric: str, financial_data: FinancialData):
        self.last_metric = metric
        self.last_financial_data = financial_data
        return super().analyze(metric, financial_data)


class SpyFinancialTrendResultFormatter(FinancialTrendResultFormatter):

    def __init__(self):
        self.last_result = None

    def format(self, result: FinancialTrendResult) -> str:
        self.last_result = result
        return super().format(result)


def create_tool() -> AnalyzeFinancialTrendTool:

    return AnalyzeFinancialTrendTool(
        trend_analyzer=SpyFinancialTrendAnalyzer(),
        trend_formatter=SpyFinancialTrendResultFormatter(),
    )


def test_analyze_financial_trend_tool_delegates_to_trend_analyzer_and_formatter():

    financial_data = create_financial_data()
    tool = create_tool()

    result = tool.execute(financial_data)

    assert tool._trend_analyzer.last_metric == "net_assets"
    assert tool._trend_analyzer.last_financial_data is financial_data
    assert tool._trend_formatter.last_result.metric == "net_assets"
    assert tool._trend_formatter.last_result.prior_value == 100000
    assert tool._trend_formatter.last_result.current_value == 270984
    assert tool._trend_formatter.last_result.absolute_change == 170984
    assert round(tool._trend_formatter.last_result.percentage_change, 2) == 170.98


def test_analyze_financial_trend_tool_returns_structured_agent_tool_result():

    financial_data = create_financial_data()
    tool = AnalyzeFinancialTrendTool(
        FinancialTrendAnalyzer(),
        FinancialTrendResultFormatter(),
    )

    result = tool.execute(financial_data)

    assert result.analysis_result.metric == "net_assets_trend"
    assert round(result.analysis_result.value, 2) == 170.98
    assert result.analysis_result.unit == "percent"


def test_analyze_financial_trend_tool_produces_formatted_result():

    financial_data = create_financial_data()
    tool = AnalyzeFinancialTrendTool(
        FinancialTrendAnalyzer(),
        FinancialTrendResultFormatter(),
    )

    result = tool.execute(financial_data)

    assert result.formatted_result == (
        "Financial trend (net_assets): "
        "prior value 100000.00, "
        "current value 270984.00, "
        "absolute change 170984.00, "
        "percentage change 170.98%"
    )


def test_analyze_financial_trend_tool_name_and_description_are_stable():

    tool = AnalyzeFinancialTrendTool(
        FinancialTrendAnalyzer(),
        FinancialTrendResultFormatter(),
    )

    assert tool.name == "analyze_financial_trend"
    assert "prior value" in tool.description.lower()
    assert "percentage change" in tool.description.lower()
    assert len(tool.description) > 0


def test_analyze_financial_trend_tool_performs_no_financial_calculations():

    financial_data = create_financial_data()
    tool = create_tool()

    tool.execute(financial_data)

    assert tool._trend_analyzer.last_metric == "net_assets"
    assert tool._trend_formatter.last_result is not None
