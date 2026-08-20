from app.application.agent.ask_question import AskQuestionUseCase
from app.application.agent.financial_agent import FinancialAgent
from app.application.agent.financial_agent_tools import (
    AnalyzeCurrentRatioTool,
    AnalyzeExtraordinaryLossTool,
    AnalyzeNetAssetChangeTool,
    AnalyzePercentageChangeTool,
)
from app.application.agent.financial_trend_agent_tool import (
    AnalyzeFinancialTrendTool,
)
from app.application.agent.financial_reasoning_prompt_builder import (
    FinancialReasoningPromptBuilder,
)
from app.application.agent.keyword_agent_tool_selector import (
    KeywordAgentToolSelector,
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


class FakeLLMClient:

    def __init__(self):
        self.last_prompt = None
        self.generate_call_count = 0

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        self.generate_call_count += 1
        return f"LLM response for: {prompt}"


class FakeFinancialDataRepository:

    def get_financial_data(self):
        return FinancialData(
            current_assets=85718,
            current_liabilities=2577,
            net_assets_beginning=100000,
            net_assets_end=270984,
            change_in_net_assets=170984,
            extraordinary_loss=0,
        )

    def save_financial_data(self, data: FinancialData) -> None:
        pass


def create_use_case(llm_client, repository):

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

    tool_selector = KeywordAgentToolSelector()

    financial_agent = FinancialAgent(
        llm_client=llm_client,
        financial_data_repository=repository,
        tools=tools,
        prompt_builder=FinancialReasoningPromptBuilder(),
        tool_selector=tool_selector,
        evidence_builder=FinancialEvidenceBuilder(),
    )

    return AskQuestionUseCase(financial_agent=financial_agent)


def test_ask_question_uses_llm_response():

    llm_client = FakeLLMClient()
    repository = FakeFinancialDataRepository()

    use_case = create_use_case(
        llm_client,
        repository,
    )

    result = use_case.execute(
        "What is the current ratio?"
    )

    assert "LLM response for:" in result
    assert "Current ratio: 33.26" in result


def test_ask_question_passes_calculated_result_to_llm():

    class FakeLLMClientWithPrompt:

        def __init__(self):
            self.last_prompt = None

        def generate(self, prompt: str) -> str:
            self.last_prompt = prompt
            return "The current ratio is 33.26."

    llm_client = FakeLLMClientWithPrompt()
    repository = FakeFinancialDataRepository()

    use_case = create_use_case(
        llm_client,
        repository,
    )

    result = use_case.execute(
        "What is the current ratio?"
    )

    assert result == "The current ratio is 33.26."

    assert "User question: what is the current ratio?" in llm_client.last_prompt
    assert "Identified financial metric: current_ratio" in llm_client.last_prompt
    assert "- current_assets: 85718" in llm_client.last_prompt
    assert "- current_liabilities: 2577" in llm_client.last_prompt
    assert "Current ratio: 33.26" in llm_client.last_prompt
    assert "Use only the financial data and calculation results provided above." in llm_client.last_prompt
    assert "Do not invent or estimate any numbers." in llm_client.last_prompt


def test_ask_question_multi_intent_produces_grounded_multi_tool_prompt():

    class FakeLLMClientWithPrompt:

        def __init__(self):
            self.last_prompt = None
            self.generate_call_count = 0

        def generate(self, prompt: str) -> str:
            self.last_prompt = prompt
            self.generate_call_count += 1
            return "Multi-metric grounded answer."

    llm_client = FakeLLMClientWithPrompt()
    repository = FakeFinancialDataRepository()

    use_case = create_use_case(
        llm_client,
        repository,
    )

    result = use_case.execute(
        "What is the current ratio and how did net assets change?"
    )

    prompt = llm_client.last_prompt

    assert result == "Multi-metric grounded answer."
    assert llm_client.generate_call_count == 1
    assert (
        "User question: what is the current ratio and how did net assets change?"
        in prompt
    )
    assert "Analysis 1:\nMetric: current_ratio" in prompt
    assert "Analysis 2:\nMetric: net_asset_change" in prompt
    assert "Current ratio: 33.26" in prompt
    assert "Net asset change: 170984.00" in prompt
    assert "- value: 33.2627" in prompt
    assert "- value: 170984" in prompt
    assert "- extraordinary_loss:" not in prompt
    assert "Do not perform new financial calculations." in prompt
    assert "Address all aspects of the user's question." in prompt


def test_ask_question_populates_reasoning_context_with_evidence():

    class CapturingPromptBuilder(FinancialReasoningPromptBuilder):

        def __init__(self):
            self.last_context = None

        def build(self, context):
            self.last_context = context
            return super().build(context)

    llm_client = FakeLLMClient()
    repository = FakeFinancialDataRepository()
    prompt_builder = CapturingPromptBuilder()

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

    financial_agent = FinancialAgent(
        llm_client=llm_client,
        financial_data_repository=repository,
        tools=tools,
        prompt_builder=prompt_builder,
        tool_selector=KeywordAgentToolSelector(),
        evidence_builder=FinancialEvidenceBuilder(),
    )
    use_case = AskQuestionUseCase(financial_agent=financial_agent)

    use_case.execute("What is the current ratio?")

    financial_data = prompt_builder.last_context.financial_data
    expected_evidence = FinancialEvidenceBuilder().build(financial_data)

    assert prompt_builder.last_context.evidence == expected_evidence
