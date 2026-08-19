from app.application.agent.financial_agent_tools import (
    AnalyzeCurrentRatioTool,
    AnalyzeExtraordinaryLossTool,
    AnalyzeNetAssetChangeTool,
    AnalyzePercentageChangeTool,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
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


class SpyFinancialAnalyzer(FinancialAnalyzer):

    def __init__(self):
        self.last_metric = None
        self.last_financial_data = None

    def analyze(self, metric: str, financial_data: FinancialData):
        self.last_metric = metric
        self.last_financial_data = financial_data
        return super().analyze(metric, financial_data)


class SpyFinancialResultFormatter(FinancialResultFormatter):

    def __init__(self):
        self.last_result = None

    def format(self, result):
        self.last_result = result
        return super().format(result)


def create_tool(tool_class):

    return tool_class(
        analyzer=SpyFinancialAnalyzer(),
        formatter=SpyFinancialResultFormatter(),
    )


def test_analyze_current_ratio_tool_delegates_to_analyzer_and_formatter():

    financial_data = create_financial_data()
    tool = create_tool(AnalyzeCurrentRatioTool)

    result = tool.execute(financial_data)

    assert tool._analyzer.last_metric == "current_ratio"
    assert tool._analyzer.last_financial_data is financial_data
    assert tool._formatter.last_result == result.analysis_result
    assert result.analysis_result.metric == "current_ratio"
    assert round(result.analysis_result.value, 2) == 33.26
    assert result.analysis_result.unit == "ratio"
    assert result.formatted_result == "Current ratio: 33.26"


def test_analyze_net_asset_change_tool_delegates_correctly():

    financial_data = create_financial_data()
    tool = create_tool(AnalyzeNetAssetChangeTool)

    result = tool.execute(financial_data)

    assert tool._analyzer.last_metric == "net_asset_change"
    assert tool._analyzer.last_financial_data is financial_data
    assert result.analysis_result.metric == "net_asset_change"
    assert result.analysis_result.value == 170984
    assert result.formatted_result == "Net asset change: 170984.00"


def test_analyze_percentage_change_tool_delegates_correctly():

    financial_data = create_financial_data()
    tool = create_tool(AnalyzePercentageChangeTool)

    result = tool.execute(financial_data)

    assert tool._analyzer.last_metric == "percentage_change"
    assert tool._analyzer.last_financial_data is financial_data
    assert result.analysis_result.metric == "percentage_change"
    assert round(result.analysis_result.value, 2) == 170.98
    assert result.formatted_result == "Percentage change: 170.98%"


def test_analyze_extraordinary_loss_tool_delegates_correctly():

    financial_data = create_financial_data()
    tool = create_tool(AnalyzeExtraordinaryLossTool)

    result = tool.execute(financial_data)

    assert tool._analyzer.last_metric == "extraordinary_loss"
    assert tool._analyzer.last_financial_data is financial_data
    assert result.analysis_result.metric == "extraordinary_loss"
    assert result.analysis_result.value == -3126
    assert result.formatted_result == "Extraordinary loss: -3126.00"


def test_tool_names_and_descriptions_are_stable():

    analyzer = FinancialAnalyzer()
    formatter = FinancialResultFormatter()

    tools = [
        AnalyzeCurrentRatioTool(analyzer, formatter),
        AnalyzeNetAssetChangeTool(analyzer, formatter),
        AnalyzePercentageChangeTool(analyzer, formatter),
        AnalyzeExtraordinaryLossTool(analyzer, formatter),
    ]

    assert [tool.name for tool in tools] == [
        "analyze_current_ratio",
        "analyze_net_asset_change",
        "analyze_percentage_change",
        "analyze_extraordinary_loss",
    ]

    for tool in tools:
        assert tool.description
        assert len(tool.description) > 0


def test_tools_return_structured_and_formatted_results():

    financial_data = create_financial_data()
    tool = AnalyzeCurrentRatioTool(
        FinancialAnalyzer(),
        FinancialResultFormatter(),
    )

    result = tool.execute(financial_data)

    assert result.analysis_result is not None
    assert result.formatted_result is not None
    assert result.analysis_result.metric == "current_ratio"
    assert "Current ratio:" in result.formatted_result
