from app.application.agent.agent_tool import AgentTool, AgentToolResult
from app.application.agent.agent_tool_selector import AgentToolSelector
from app.application.agent.financial_agent import FinancialAgent
from app.application.agent.financial_reasoning_prompt_builder import (
    FinancialReasoningPromptBuilder,
)
from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_evidence_builder import FinancialEvidenceBuilder
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)
from app.domain.services.financial_trend_analyzer import FinancialTrendAnalyzer
from app.domain.services.financial_trend_result_formatter import (
    FinancialTrendResultFormatter,
)
from app.application.agent.keyword_agent_tool_selector import (
    KeywordAgentToolSelector,
)
from app.application.agent.llm_agent_tool_selector import (
    LLMAgentToolSelector,
)
from app.application.agent.financial_agent_tools import (
    AnalyzeCurrentRatioTool,
    AnalyzeExtraordinaryLossTool,
    AnalyzeNetAssetChangeTool,
    AnalyzePercentageChangeTool,
)
from app.application.agent.financial_trend_agent_tool import (
    AnalyzeFinancialTrendTool,
)

import pytest


class FakeLLMClient:

    def __init__(self):
        self.last_prompt = None
        self.generate_call_count = 0

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        self.generate_call_count += 1
        return f"LLM response for: {prompt}"


class CountingFinancialDataRepository:

    def __init__(self, financial_data: FinancialData):
        self.financial_data = financial_data
        self.get_call_count = 0

    def get_financial_data(self):
        self.get_call_count += 1
        return self.financial_data

    def save_financial_data(self, data: FinancialData) -> None:
        self.financial_data = data


class CapturingPromptBuilder(FinancialReasoningPromptBuilder):

    def __init__(self):
        self.last_context = None

    def build(self, context):
        self.last_context = context
        return super().build(context)


class RecordingAgentTool(AgentTool):

    def __init__(
        self,
        name: str,
        description: str,
        analysis_result: FinancialAnalysisResult,
        formatted_result: str,
    ):
        self._name = name
        self._description = description
        self._analysis_result = analysis_result
        self._formatted_result = formatted_result
        self.execute_called = False
        self.execute_call_count = 0
        self.last_financial_data = None

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    def execute(self, financial_data: FinancialData) -> AgentToolResult:
        self.execute_called = True
        self.execute_call_count += 1
        self.last_financial_data = financial_data
        return AgentToolResult(
            analysis_result=self._analysis_result,
            formatted_result=self._formatted_result,
        )


class FixedAgentToolSelector(AgentToolSelector):

    def __init__(self, tool_names: list[str]):
        self.tool_names = tool_names

    def select(self, question: str, tools: dict[str, AgentTool]):
        return [tools[name] for name in self.tool_names]


def create_recording_tools():

    return [
        RecordingAgentTool(
            name="analyze_current_ratio",
            description="Analyze current ratio.",
            analysis_result=FinancialAnalysisResult(
                metric="current_ratio",
                value=33.2627,
                unit="ratio",
            ),
            formatted_result="Current ratio: 33.26",
        ),
        RecordingAgentTool(
            name="analyze_net_asset_change",
            description="Analyze net asset change.",
            analysis_result=FinancialAnalysisResult(
                metric="net_asset_change",
                value=170984,
                unit="currency",
            ),
            formatted_result="Net asset change: 170984.00",
        ),
        RecordingAgentTool(
            name="analyze_percentage_change",
            description="Analyze percentage change.",
            analysis_result=FinancialAnalysisResult(
                metric="percentage_change",
                value=170.98,
                unit="percent",
            ),
            formatted_result="Percentage change: 170.98%",
        ),
        RecordingAgentTool(
            name="analyze_extraordinary_loss",
            description="Analyze extraordinary loss.",
            analysis_result=FinancialAnalysisResult(
                metric="extraordinary_loss",
                value=0,
                unit="currency",
            ),
            formatted_result="Extraordinary loss: 0.00",
        ),
    ]


def create_financial_data() -> FinancialData:
    return FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=0,
    )


class ScriptedLLMClient:

    def __init__(self, response: str):
        self.response = response
        self.last_prompt = None

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        return self.response


def create_expected_evidence(financial_data: FinancialData):

    return FinancialEvidenceBuilder().build(financial_data)


EVIDENCE_METRIC_ORDER = [
    "current_assets",
    "current_liabilities",
    "net_assets_beginning",
    "net_assets_end",
    "change_in_net_assets",
    "extraordinary_loss",
]


def assert_prompt_contains_expected_evidence_lines(
    prompt: str,
    financial_data: FinancialData,
):

    assert "Evidence / Source Facts:" in prompt

    expected_evidence = create_expected_evidence(financial_data)

    for item in expected_evidence:
        expected_line = (
            f"- {item.metric} = {item.value} (source: {item.source})"
        )
        assert expected_line in prompt
        assert "(source: financial_data)" in expected_line

    for index in range(len(EVIDENCE_METRIC_ORDER) - 1):
        current_metric = EVIDENCE_METRIC_ORDER[index]
        next_metric = EVIDENCE_METRIC_ORDER[index + 1]
        assert prompt.index(f"- {current_metric} =") < prompt.index(
            f"- {next_metric} ="
        )


def extract_evidence_section(prompt: str) -> str:

    start = prompt.index("Evidence / Source Facts:")

    if "Retrieved Document Excerpts:" in prompt:
        end = prompt.index("Retrieved Document Excerpts:", start)
    else:
        end = prompt.index("Instructions:", start)

    return prompt[start:end]


def assert_evidence_section_has_no_fake_provenance(prompt: str):

    evidence_section = extract_evidence_section(prompt)

    assert "page" not in evidence_section.lower()
    assert ".pdf" not in evidence_section
    assert "document citation" not in evidence_section.lower()


def assert_prompt_contains_grounding_instruction_contract(prompt: str):

    assert (
        "Use only the provided financial facts, deterministic analysis "
        "results, and evidence."
    ) in prompt
    assert "Do not introduce unsupported financial claims." in prompt
    assert (
        "Treat the provided evidence/source information as the supporting "
        "basis for financial facts."
    ) in prompt


def assert_prompt_contains_full_grounding_contract(prompt: str):

    assert_prompt_contains_grounding_instruction_contract(prompt)
    assert "Do not invent financial values." in prompt
    assert "Do not estimate missing values." in prompt


def create_financial_agent(
    llm_client,
    repository,
    tools=None,
    prompt_builder=None,
    tool_selector=None,
    evidence_builder=None,
    document_context_retriever=None,
    retrieval_top_k=3,
):

    if tools is None:
        analyzer = FinancialAnalyzer()
        formatter = FinancialResultFormatter()
        trend_analyzer = FinancialTrendAnalyzer()
        trend_formatter = FinancialTrendResultFormatter()
        tools = [
            AnalyzeCurrentRatioTool(analyzer, formatter),
            AnalyzeNetAssetChangeTool(analyzer, formatter),
            AnalyzePercentageChangeTool(analyzer, formatter),
            AnalyzeExtraordinaryLossTool(analyzer, formatter),
            AnalyzeFinancialTrendTool(trend_analyzer, trend_formatter),
        ]

    if prompt_builder is None:
        prompt_builder = FinancialReasoningPromptBuilder()

    if tool_selector is None:
        tool_selector = KeywordAgentToolSelector()

    if evidence_builder is None:
        evidence_builder = FinancialEvidenceBuilder()

    return FinancialAgent(
        llm_client=llm_client,
        financial_data_repository=repository,
        tools=tools,
        prompt_builder=prompt_builder,
        tool_selector=tool_selector,
        evidence_builder=evidence_builder,
        document_context_retriever=document_context_retriever,
        retrieval_top_k=retrieval_top_k,
    )


def test_selected_tool_is_executed():

    tools = create_recording_tools()
    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(create_financial_data()),
        tools=tools,
    )

    agent.run("What is the current ratio?")

    assert tools[0].execute_called is True
    assert tools[1].execute_called is False
    assert tools[2].execute_called is False
    assert tools[3].execute_called is False


def test_financial_agent_retrieves_repository_data_once():

    repository = CountingFinancialDataRepository(create_financial_data())
    tools = create_recording_tools()
    agent = create_financial_agent(
        FakeLLMClient(),
        repository,
        tools=tools,
    )

    agent.run("What is the current ratio?")

    assert repository.get_call_count == 1


def test_same_financial_data_used_for_tool_and_reasoning_context():

    repository = CountingFinancialDataRepository(create_financial_data())
    tools = create_recording_tools()
    prompt_builder = CapturingPromptBuilder()
    agent = create_financial_agent(
        FakeLLMClient(),
        repository,
        tools=tools,
        prompt_builder=prompt_builder,
    )

    agent.run("What is the current ratio?")

    assert tools[0].last_financial_data is repository.financial_data
    assert prompt_builder.last_context.financial_data is repository.financial_data
    assert prompt_builder.last_context.evidence == create_expected_evidence(
        repository.financial_data
    )


def test_reasoning_context_contains_expected_evidence():

    repository = CountingFinancialDataRepository(create_financial_data())
    prompt_builder = CapturingPromptBuilder()
    agent = create_financial_agent(
        FakeLLMClient(),
        repository,
        tools=create_recording_tools(),
        prompt_builder=prompt_builder,
    )

    agent.run("What is the current ratio?")

    assert prompt_builder.last_context.evidence == create_expected_evidence(
        repository.financial_data
    )
    assert prompt_builder.last_context.evidence[0].metric == "current_assets"
    assert prompt_builder.last_context.evidence[0].value == (
        repository.financial_data.current_assets
    )
    assert prompt_builder.last_context.evidence[0].source == "financial_data"


def test_single_tool_final_prompt_includes_evidence_section():

    repository = CountingFinancialDataRepository(create_financial_data())
    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        repository,
        tools=create_recording_tools(),
    )

    agent.run("What is the current ratio?")

    assert_prompt_contains_expected_evidence_lines(
        llm_client.last_prompt,
        repository.financial_data,
    )
    assert_prompt_contains_grounding_instruction_contract(
        llm_client.last_prompt
    )
    assert_evidence_section_has_no_fake_provenance(llm_client.last_prompt)


def test_final_prompt_evidence_matches_repository_financial_data():

    repository = CountingFinancialDataRepository(create_financial_data())
    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        repository,
        tools=create_recording_tools(),
    )

    agent.run("What is the current ratio?")

    expected_evidence = create_expected_evidence(repository.financial_data)

    for item in expected_evidence:
        assert (
            f"- {item.metric} = {item.value} (source: {item.source})"
            in llm_client.last_prompt
        )


def test_multi_tool_final_prompt_places_evidence_before_instructions():

    repository = CountingFinancialDataRepository(create_financial_data())
    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        repository,
        tools=create_recording_tools(),
        tool_selector=FixedAgentToolSelector(
            [
                "analyze_current_ratio",
                "analyze_net_asset_change",
            ]
        ),
    )

    agent.run("What is the current ratio and net asset change?")

    prompt = llm_client.last_prompt

    assert prompt.index("Analysis 2:") < prompt.index("Evidence / Source Facts:")
    assert prompt.index("Evidence / Source Facts:") < prompt.index("Instructions:")
    assert_prompt_contains_expected_evidence_lines(
        prompt,
        repository.financial_data,
    )


def test_ratio_question_final_prompt_includes_analysis_and_evidence():

    repository = CountingFinancialDataRepository(create_financial_data())
    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        repository,
    )

    agent.run("What is the current ratio?")

    prompt = llm_client.last_prompt
    financial_data = repository.financial_data

    assert f"- current_assets: {financial_data.current_assets}" in prompt
    assert f"- current_liabilities: {financial_data.current_liabilities}" in prompt
    assert "Identified financial metric: current_ratio" in prompt
    assert "Current ratio: 33.26" in prompt
    assert "- value: 33.2627" in prompt
    assert "Evidence / Source Facts:" in prompt
    assert (
        f"- current_assets = {financial_data.current_assets} "
        f"(source: financial_data)"
    ) in prompt
    assert (
        f"- current_liabilities = {financial_data.current_liabilities} "
        f"(source: financial_data)"
    ) in prompt
    assert_prompt_contains_full_grounding_contract(prompt)


def test_trend_question_final_prompt_includes_analysis_and_evidence():

    repository = CountingFinancialDataRepository(create_financial_data())
    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        repository,
    )

    agent.run("What is the trend in net assets?")

    prompt = llm_client.last_prompt
    financial_data = repository.financial_data
    expected_trend_result = (
        "Financial trend (net_assets): "
        "prior value 100000.00, "
        "current value 270984.00, "
        "absolute change 170984.00, "
        "percentage change 170.98%"
    )

    assert expected_trend_result in prompt
    assert "Identified financial metric: net_assets_trend" in prompt
    assert "Evidence / Source Facts:" in prompt
    assert (
        f"- net_assets_beginning = {financial_data.net_assets_beginning} "
        f"(source: financial_data)"
    ) in prompt
    assert (
        f"- net_assets_end = {financial_data.net_assets_end} "
        f"(source: financial_data)"
    ) in prompt
    assert prompt.index(expected_trend_result) < prompt.index(
        "Evidence / Source Facts:"
    )
    assert_prompt_contains_expected_evidence_lines(prompt, financial_data)
    assert_prompt_contains_full_grounding_contract(prompt)


def test_unsupported_revenue_question_fails_before_prompt_with_keyword_selector():

    llm_client = FakeLLMClient()
    repository = CountingFinancialDataRepository(create_financial_data())
    agent = create_financial_agent(
        llm_client,
        repository,
    )

    with pytest.raises(ValueError, match="Unable to identify financial metric"):
        agent.run("What is the revenue?")

    assert llm_client.generate_call_count == 0


def test_unsupported_revenue_question_prompt_includes_grounding_contract():

    llm_client = FakeLLMClient()
    repository = CountingFinancialDataRepository(create_financial_data())
    agent = create_financial_agent(
        llm_client,
        repository,
        tool_selector=FixedAgentToolSelector(["analyze_current_ratio"]),
    )

    agent.run("What is the revenue?")

    prompt = llm_client.last_prompt

    assert "User question: what is the revenue?" in prompt
    assert_prompt_contains_full_grounding_contract(prompt)
    evidence_section = extract_evidence_section(prompt)
    assert "revenue" not in evidence_section.lower()


def test_grounded_prompt_is_produced():

    tools = create_recording_tools()
    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(create_financial_data()),
        tools=tools,
    )

    agent.run("What is the current ratio?")

    assert "User question: what is the current ratio?" in llm_client.last_prompt
    assert "Identified financial metric: current_ratio" in llm_client.last_prompt
    assert "- current_assets: 85718" in llm_client.last_prompt
    assert "- current_liabilities: 2577" in llm_client.last_prompt
    assert "Current ratio: 33.26" in llm_client.last_prompt
    assert "Use only the financial data and calculation results provided above." in llm_client.last_prompt


def test_llm_receives_grounded_prompt_and_returns_final_answer():

    class FakeLLMClientWithPrompt:

        def __init__(self):
            self.last_prompt = None

        def generate(self, prompt: str) -> str:
            self.last_prompt = prompt
            return "The current ratio is 33.26."

    llm_client = FakeLLMClientWithPrompt()
    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(create_financial_data()),
        tools=create_recording_tools(),
    )

    answer = agent.run("What is the current ratio?")

    assert answer == "The current ratio is 33.26."
    assert "Do not invent or estimate any numbers." in llm_client.last_prompt


def test_financial_agent_runs_with_llm_agent_tool_selector():

    tools = create_recording_tools()
    repository = CountingFinancialDataRepository(create_financial_data())
    prompt_builder = CapturingPromptBuilder()
    selector_llm = ScriptedLLMClient("analyze_current_ratio")
    answer_llm = FakeLLMClient()

    agent = create_financial_agent(
        answer_llm,
        repository,
        tools=tools,
        prompt_builder=prompt_builder,
        tool_selector=LLMAgentToolSelector(llm_client=selector_llm),
    )

    answer = agent.run("What is the current ratio?")

    assert tools[0].execute_called is True
    assert tools[1].execute_called is False
    assert tools[2].execute_called is False
    assert tools[3].execute_called is False
    assert repository.get_call_count == 1
    assert tools[0].last_financial_data is repository.financial_data
    assert prompt_builder.last_context.financial_data is repository.financial_data
    assert "User question: what is the current ratio?" in answer_llm.last_prompt
    assert "Identified financial metric: current_ratio" in answer_llm.last_prompt
    assert "Current ratio: 33.26" in answer_llm.last_prompt
    assert "Use only the financial data and calculation results provided above." in answer_llm.last_prompt
    assert "LLM response for:" in answer
    assert "what is the current ratio?" in selector_llm.last_prompt
    assert "analyze_current_ratio" in selector_llm.last_prompt


def test_financial_agent_with_llm_selector_uses_deterministic_analyzer():

    class FakeLLMClientWithPrompt:

        def __init__(self):
            self.last_prompt = None

        def generate(self, prompt: str) -> str:
            self.last_prompt = prompt
            return "The current ratio is 33.26."

    answer_llm = FakeLLMClientWithPrompt()
    selector_llm = ScriptedLLMClient("analyze_current_ratio")
    repository = CountingFinancialDataRepository(create_financial_data())

    agent = create_financial_agent(
        answer_llm,
        repository,
        tool_selector=LLMAgentToolSelector(llm_client=selector_llm),
    )

    answer = agent.run("What is the current ratio?")

    assert answer == "The current ratio is 33.26."
    assert repository.get_call_count == 1
    assert "Current ratio: 33.26" in answer_llm.last_prompt
    assert "Do not invent or estimate any numbers." in answer_llm.last_prompt


def test_multiple_selected_tools_are_all_executed_in_selector_order():

    tools = create_recording_tools()
    repository = CountingFinancialDataRepository(create_financial_data())
    prompt_builder = CapturingPromptBuilder()
    llm_client = FakeLLMClient()

    agent = create_financial_agent(
        llm_client,
        repository,
        tools=tools,
        prompt_builder=prompt_builder,
        tool_selector=FixedAgentToolSelector(
            [
                "analyze_net_asset_change",
                "analyze_current_ratio",
            ]
        ),
    )

    agent.run("What is the current ratio and net asset change?")

    assert tools[1].execute_called is True
    assert tools[0].execute_called is True
    assert tools[2].execute_called is False
    assert tools[3].execute_called is False
    assert repository.get_call_count == 1
    assert tools[0].last_financial_data is repository.financial_data
    assert tools[1].last_financial_data is repository.financial_data
    assert prompt_builder.last_context.financial_data is repository.financial_data
    assert [
        result.metric for result in prompt_builder.last_context.analysis_results
    ] == ["net_asset_change", "current_ratio"]
    assert prompt_builder.last_context.formatted_results == [
        "Net asset change: 170984.00",
        "Current ratio: 33.26",
    ]
    assert llm_client.generate_call_count == 1
    assert "Analysis 1:\nMetric: net_asset_change" in llm_client.last_prompt
    assert "Analysis 2:\nMetric: current_ratio" in llm_client.last_prompt
    assert llm_client.last_prompt.index("Analysis 1:") < llm_client.last_prompt.index("Analysis 2:")


def test_duplicate_selected_tools_are_executed_once():

    tools = create_recording_tools()
    repository = CountingFinancialDataRepository(create_financial_data())
    prompt_builder = CapturingPromptBuilder()

    agent = create_financial_agent(
        FakeLLMClient(),
        repository,
        tools=tools,
        prompt_builder=prompt_builder,
        tool_selector=FixedAgentToolSelector(
            [
                "analyze_current_ratio",
                "analyze_current_ratio",
            ]
        ),
    )

    agent.run("What is the current ratio?")

    assert tools[0].execute_called is True
    assert tools[0].execute_call_count == 1
    assert repository.get_call_count == 1
    assert len(prompt_builder.last_context.analysis_results) == 1
    assert prompt_builder.last_context.analysis_results[0].metric == (
        "current_ratio"
    )


def test_multi_tool_prompt_contains_all_results_and_relevant_source_fields():

    tools = create_recording_tools()
    llm_client = FakeLLMClient()

    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(create_financial_data()),
        tools=tools,
        tool_selector=FixedAgentToolSelector(
            [
                "analyze_current_ratio",
                "analyze_net_asset_change",
            ]
        ),
    )

    agent.run("What is the current ratio and net asset change?")

    prompt = llm_client.last_prompt

    assert "Analysis 1:\nMetric: current_ratio" in prompt
    assert "Analysis 2:\nMetric: net_asset_change" in prompt
    assert prompt.index("Analysis 1:") < prompt.index("Analysis 2:")
    assert "- current_assets: 85718" in prompt
    assert "- current_liabilities: 2577" in prompt
    assert "- net_assets_beginning: 100000" in prompt
    assert "- net_assets_end: 270984" in prompt
    assert "- change_in_net_assets: 170984" in prompt
    assert "Current ratio: 33.26" in prompt
    assert "Net asset change: 170984.00" in prompt
    assert "- extraordinary_loss:" not in prompt
    assert "Use only the financial data and calculation results provided above." in prompt


def test_keyword_selector_executes_multiple_tools_for_multi_intent_question():

    tools = create_recording_tools()
    repository = CountingFinancialDataRepository(create_financial_data())
    prompt_builder = CapturingPromptBuilder()
    llm_client = FakeLLMClient()

    agent = create_financial_agent(
        llm_client,
        repository,
        tools=tools,
        prompt_builder=prompt_builder,
    )

    agent.run(
        "What is the current ratio and how did net assets change?"
    )

    assert tools[0].execute_called is True
    assert tools[1].execute_called is True
    assert tools[2].execute_called is False
    assert tools[3].execute_called is False
    assert repository.get_call_count == 1
    assert tools[0].last_financial_data is repository.financial_data
    assert tools[1].last_financial_data is repository.financial_data
    assert prompt_builder.last_context.financial_data is repository.financial_data
    assert [
        result.metric for result in prompt_builder.last_context.analysis_results
    ] == ["current_ratio", "net_asset_change"]
    assert prompt_builder.last_context.formatted_results == [
        "Current ratio: 33.26",
        "Net asset change: 170984.00",
    ]
    assert "Analysis 1:\nMetric: current_ratio" in llm_client.last_prompt
    assert "Analysis 2:\nMetric: net_asset_change" in llm_client.last_prompt
    assert llm_client.last_prompt.index("Analysis 1:") < llm_client.last_prompt.index("Analysis 2:")
    assert llm_client.generate_call_count == 1
    assert "Current ratio: 33.26" in llm_client.last_prompt
    assert "Net asset change: 170984.00" in llm_client.last_prompt


def test_trend_question_executes_financial_trend_tool_and_preserves_rich_result():

    repository = CountingFinancialDataRepository(create_financial_data())
    prompt_builder = CapturingPromptBuilder()
    llm_client = FakeLLMClient()

    agent = create_financial_agent(
        llm_client,
        repository,
        prompt_builder=prompt_builder,
    )

    agent.run("What is the trend in net assets?")

    assert repository.get_call_count == 1
    assert llm_client.generate_call_count == 1
    assert [
        result.metric for result in prompt_builder.last_context.analysis_results
    ] == ["net_assets_trend"]
    assert prompt_builder.last_context.formatted_results[0] == (
        "Financial trend (net_assets): "
        "prior value 100000.00, "
        "current value 270984.00, "
        "absolute change 170984.00, "
        "percentage change 170.98%"
    )
    assert "prior value 100000.00" in llm_client.last_prompt
    assert "current value 270984.00" in llm_client.last_prompt
    assert "absolute change 170984.00" in llm_client.last_prompt
    assert "percentage change 170.98%" in llm_client.last_prompt
    assert "Identified financial metric: net_assets_trend" in llm_client.last_prompt
    assert "Evidence / Source Facts:" in llm_client.last_prompt
    assert_prompt_contains_expected_evidence_lines(
        llm_client.last_prompt,
        repository.financial_data,
    )


def test_financial_agent_with_llm_selector_selects_financial_trend_tool():

    repository = CountingFinancialDataRepository(create_financial_data())
    prompt_builder = CapturingPromptBuilder()
    selector_llm = ScriptedLLMClient("analyze_financial_trend")
    answer_llm = FakeLLMClient()

    agent = create_financial_agent(
        answer_llm,
        repository,
        prompt_builder=prompt_builder,
        tool_selector=LLMAgentToolSelector(llm_client=selector_llm),
    )

    agent.run("What is the trend in net assets?")

    assert repository.get_call_count == 1
    assert answer_llm.generate_call_count == 1
    assert prompt_builder.last_context.financial_data is repository.financial_data
    assert [
        result.metric for result in prompt_builder.last_context.analysis_results
    ] == ["net_assets_trend"]
    assert prompt_builder.last_context.formatted_results[0] == (
        "Financial trend (net_assets): "
        "prior value 100000.00, "
        "current value 270984.00, "
        "absolute change 170984.00, "
        "percentage change 170.98%"
    )
    assert "analyze_financial_trend" in selector_llm.last_prompt
    assert "prior value" in selector_llm.last_prompt
    assert "percentage change" in selector_llm.last_prompt
    assert "prior value 100000.00" in answer_llm.last_prompt
    assert "percentage change 170.98%" in answer_llm.last_prompt
    assert "Identified financial metric: net_assets_trend" in answer_llm.last_prompt
