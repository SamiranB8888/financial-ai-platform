from app.application.agent.ask_question import AskQuestionUseCase
from app.application.agent.financial_agent import FinancialAgent
from app.application.agent.financial_agent_tools import (
    AnalyzeCurrentRatioTool,
    AnalyzeExtraordinaryLossTool,
    AnalyzeNetAssetChangeTool,
    AnalyzePercentageChangeTool,
)
from app.application.agent.financial_reasoning_prompt_builder import (
    FinancialReasoningPromptBuilder,
)
from app.application.agent.keyword_agent_tool_selector import (
    KeywordAgentToolSelector,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)
from app.domain.services.question_metric_mapper import QuestionMetricMapper


class FakeLLMClient:

    def __init__(self):
        self.last_prompt = None

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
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
    tools = [
        AnalyzeCurrentRatioTool(analyzer, formatter),
        AnalyzeNetAssetChangeTool(analyzer, formatter),
        AnalyzePercentageChangeTool(analyzer, formatter),
        AnalyzeExtraordinaryLossTool(analyzer, formatter),
    ]

    tool_selector = KeywordAgentToolSelector(
        metric_mapper=QuestionMetricMapper(),
    )

    financial_agent = FinancialAgent(
        llm_client=llm_client,
        financial_data_repository=repository,
        tools=tools,
        prompt_builder=FinancialReasoningPromptBuilder(),
        tool_selector=tool_selector,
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

    