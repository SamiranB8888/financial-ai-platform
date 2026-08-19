import pytest

from app.application.agent.agent_tool import AgentTool, AgentToolResult
from app.application.agent.llm_agent_tool_selector import LLMAgentToolSelector
from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData


class ScriptedLLMClient:

    def __init__(self, response: str):
        self.response = response
        self.last_prompt = None

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        return self.response


class StubAgentTool(AgentTool):

    def __init__(self, name: str, description: str):
        self._name = name
        self._description = description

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
        "analyze_current_ratio": StubAgentTool(
            "analyze_current_ratio",
            "Analyze the current ratio using current assets and current liabilities.",
        ),
        "analyze_net_asset_change": StubAgentTool(
            "analyze_net_asset_change",
            "Analyze the change in net assets between the beginning and end of the period.",
        ),
        "analyze_percentage_change": StubAgentTool(
            "analyze_percentage_change",
            "Analyze the percentage change in net assets over the period.",
        ),
        "analyze_extraordinary_loss": StubAgentTool(
            "analyze_extraordinary_loss",
            "Analyze the extraordinary loss from financial data.",
        ),
        "analyze_financial_trend": StubAgentTool(
            "analyze_financial_trend",
            (
                "Analyze the trend and change of net assets over the available "
                "period, including prior value, current value, absolute "
                "change, and percentage change."
            ),
        ),
    }


def test_llm_selects_current_ratio_tool():

    llm_client = ScriptedLLMClient("analyze_current_ratio")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    selected_tools = selector.select("What is the current ratio?", tools)

    assert isinstance(selected_tools, list)
    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_current_ratio"


def test_llm_selects_net_asset_change_tool():

    llm_client = ScriptedLLMClient("analyze_net_asset_change")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    selected_tools = selector.select("What is the net asset change?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_net_asset_change"


def test_llm_selects_percentage_change_tool():

    llm_client = ScriptedLLMClient("analyze_percentage_change")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    selected_tools = selector.select("What is the percentage change?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_percentage_change"


def test_llm_selects_extraordinary_loss_tool():

    llm_client = ScriptedLLMClient("analyze_extraordinary_loss")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    selected_tools = selector.select("What is the extraordinary loss?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_extraordinary_loss"


def test_llm_selects_financial_trend_tool():

    llm_client = ScriptedLLMClient("analyze_financial_trend")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    selected_tools = selector.select("What is the trend in net assets?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_financial_trend"


def test_invalid_tool_name_raises_value_error():

    llm_client = ScriptedLLMClient("some_unknown_tool")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    with pytest.raises(ValueError, match="LLM selected unknown tool"):
        selector.select("What is the current ratio?", tools)


def test_llm_response_containing_explanation_raises_value_error():

    llm_client = ScriptedLLMClient(
        "analyze_current_ratio because this is a ratio question"
    )
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    with pytest.raises(ValueError, match="LLM selected unknown tool"):
        selector.select("What is the current ratio?", tools)


def test_empty_response_raises_value_error():

    llm_client = ScriptedLLMClient("   ")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    with pytest.raises(
        ValueError,
        match="LLM tool selection returned an empty response",
    ):
        selector.select("What is the current ratio?", tools)


def test_whitespace_around_valid_tool_name_is_accepted_after_stripping():

    llm_client = ScriptedLLMClient("  analyze_financial_trend  ")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    selected_tools = selector.select("What is the trend in net assets?", tools)

    assert len(selected_tools) == 1
    assert selected_tools[0].name == "analyze_financial_trend"


def test_selection_prompt_contains_question_tools_and_instructions():

    llm_client = ScriptedLLMClient("analyze_current_ratio")
    selector = LLMAgentToolSelector(llm_client=llm_client)
    tools = create_tools()

    selector.select("What is the current ratio?", tools)

    prompt = llm_client.last_prompt

    assert "User question:\nWhat is the current ratio?" in prompt
    assert "analyze_current_ratio" in prompt
    assert "analyze_net_asset_change" in prompt
    assert "analyze_percentage_change" in prompt
    assert "analyze_extraordinary_loss" in prompt
    assert "analyze_financial_trend" in prompt
    assert tools["analyze_current_ratio"].description in prompt
    assert tools["analyze_net_asset_change"].description in prompt
    assert tools["analyze_percentage_change"].description in prompt
    assert tools["analyze_extraordinary_loss"].description in prompt
    assert tools["analyze_financial_trend"].description in prompt
    assert "prior value" in prompt
    assert "percentage change" in prompt
    assert "Select exactly one tool." in prompt
    assert "Return only the tool name." in prompt
    assert "Allowed tool names:" in prompt
