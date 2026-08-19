import pytest

from app.application.agent.agent_tool import AgentTool, AgentToolResult
from app.application.agent.keyword_agent_tool_selector import (
    KeywordAgentToolSelector,
)
from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.services.question_metric_mapper import QuestionMetricMapper


class StubAgentTool(AgentTool):

    def __init__(self, name: str):
        self._name = name
        self._description = f"Stub tool for {name}."

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    def execute(self, financial_data: FinancialData) -> AgentToolResult:
        return AgentToolResult(
            analysis_result=FinancialAnalysisResult(
                metric="current_ratio",
                value=0,
                unit="ratio",
            ),
            formatted_result="stub",
        )


def create_tools() -> dict[str, AgentTool]:
    return {
        "analyze_current_ratio": StubAgentTool("analyze_current_ratio"),
        "analyze_net_asset_change": StubAgentTool("analyze_net_asset_change"),
        "analyze_percentage_change": StubAgentTool("analyze_percentage_change"),
        "analyze_extraordinary_loss": StubAgentTool("analyze_extraordinary_loss"),
    }


def create_selector() -> KeywordAgentToolSelector:
    return KeywordAgentToolSelector(
        metric_mapper=QuestionMetricMapper(),
    )


def test_current_ratio_question_selects_analyze_current_ratio_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tool = selector.select("What is the current ratio?", tools)

    assert selected_tool.name == "analyze_current_ratio"


def test_net_asset_change_question_selects_analyze_net_asset_change_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tool = selector.select("What is the net asset change?", tools)

    assert selected_tool.name == "analyze_net_asset_change"


def test_percentage_change_question_selects_analyze_percentage_change_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tool = selector.select("What is the percentage change?", tools)

    assert selected_tool.name == "analyze_percentage_change"


def test_extraordinary_loss_question_selects_analyze_extraordinary_loss_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tool = selector.select("What is the extraordinary loss?", tools)

    assert selected_tool.name == "analyze_extraordinary_loss"


def test_unsupported_question_preserves_existing_failure_behavior():

    selector = create_selector()
    tools = create_tools()

    with pytest.raises(ValueError, match="Unable to identify financial metric"):
        selector.select("What is the revenue growth?", tools)


def test_mapped_metric_without_registered_tool_raises_clear_value_error():

    selector = create_selector()
    tools = {
        "analyze_net_asset_change": StubAgentTool("analyze_net_asset_change"),
        "analyze_percentage_change": StubAgentTool("analyze_percentage_change"),
        "analyze_extraordinary_loss": StubAgentTool("analyze_extraordinary_loss"),
    }

    with pytest.raises(
        ValueError,
        match="No tool registered for financial metric: current_ratio",
    ):
        selector.select("What is the current ratio?", tools)
