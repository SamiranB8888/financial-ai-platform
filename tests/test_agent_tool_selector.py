import pytest

from app.application.agent.agent_tool import AgentTool, AgentToolResult
from app.application.agent.keyword_agent_tool_selector import (
    KeywordAgentToolSelector,
)
from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData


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
        "analyze_financial_trend": StubAgentTool("analyze_financial_trend"),
    }


def create_selector() -> KeywordAgentToolSelector:
    return KeywordAgentToolSelector()


def test_selector_returns_a_list():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select("What is the current ratio?", tools)

    assert isinstance(selected_tools, list)


def test_current_ratio_question_selects_analyze_current_ratio_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select("What is the current ratio?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_current_ratio"


def test_net_asset_change_question_selects_analyze_net_asset_change_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select("What is the net asset change?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_net_asset_change"


def test_percentage_change_question_selects_analyze_percentage_change_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select("What is the percentage change?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_percentage_change"


def test_extraordinary_loss_question_selects_analyze_extraordinary_loss_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select("What is the extraordinary loss?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_extraordinary_loss"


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
        match="No tool registered for financial intent: current_ratio",
    ):
        selector.select("What is the current ratio?", tools)


def test_trend_question_selects_analyze_financial_trend_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select(
        "What is the trend in net assets?",
        tools,
    )

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_financial_trend"


@pytest.mark.parametrize(
    "question",
    [
        "How have net assets changed?",
        "Show the net asset trend.",
        "How much have net assets grown?",
        "What was the change in net assets over the period?",
    ],
)
def test_trend_phrases_select_analyze_financial_trend_tool(question):

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select(question, tools)

    assert [tool.name for tool in selected_tools] == ["analyze_financial_trend"]


def test_net_asset_change_question_still_selects_net_asset_change_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select("What is the net asset change?", tools)

    assert [tool.name for tool in selected_tools] == ["analyze_net_asset_change"]


def test_trend_and_current_ratio_select_multiple_tools_in_order():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select(
        "What is the current ratio and what is the trend in net assets?",
        tools,
    )

    assert [tool.name for tool in selected_tools] == [
        "analyze_current_ratio",
        "analyze_financial_trend",
    ]


def test_duplicate_trend_intent_returns_single_trend_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select(
        "What is the trend in net assets and the net asset trend?",
        tools,
    )

    assert [tool.name for tool in selected_tools] == ["analyze_financial_trend"]


def test_multi_intent_question_selects_current_ratio_and_net_asset_change_tools():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select(
        "What is the current ratio and how did net assets change?",
        tools,
    )

    assert [tool.name for tool in selected_tools] == [
        "analyze_current_ratio",
        "analyze_net_asset_change",
    ]


def test_multi_intent_question_selects_net_asset_change_and_percentage_change_tools():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select(
        "How did net assets change and what is the percentage change?",
        tools,
    )

    assert [tool.name for tool in selected_tools] == [
        "analyze_net_asset_change",
        "analyze_percentage_change",
    ]


def test_multi_intent_question_selects_three_tools_in_question_order():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select(
        (
            "What is the current ratio, percentage change, "
            "and extraordinary loss?"
        ),
        tools,
    )

    assert [tool.name for tool in selected_tools] == [
        "analyze_current_ratio",
        "analyze_percentage_change",
        "analyze_extraordinary_loss",
    ]


def test_duplicate_intent_returns_single_tool():

    selector = create_selector()
    tools = create_tools()

    selected_tools = selector.select(
        "What is the current ratio and current ratio?",
        tools,
    )

    assert [tool.name for tool in selected_tools] == ["analyze_current_ratio"]


def test_multi_intent_selection_preserves_deterministic_ordering():

    selector = create_selector()
    tools = create_tools()

    question = (
        "What is the extraordinary loss and what is the current ratio?"
    )

    first_selection = selector.select(question, tools)
    second_selection = selector.select(question, tools)

    assert [tool.name for tool in first_selection] == [
        "analyze_extraordinary_loss",
        "analyze_current_ratio",
    ]
    assert first_selection == second_selection
