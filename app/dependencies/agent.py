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
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)
from app.domain.services.question_metric_mapper import QuestionMetricMapper
from app.infrastructure.llm.fake_llm_client import FakeLLMClient
from app.infrastructure.repositories.financial_data_repository import (
    InMemoryFinancialDataRepository,
)


financial_data_repository = InMemoryFinancialDataRepository()


def get_ask_question_use_case() -> AskQuestionUseCase:

    llm_client = FakeLLMClient()

    analyzer = FinancialAnalyzer()

    formatter = FinancialResultFormatter()

    metric_mapper = QuestionMetricMapper()

    prompt_builder = FinancialReasoningPromptBuilder()

    tools = [
        AnalyzeCurrentRatioTool(
            analyzer,
            formatter,
        ),
        AnalyzeNetAssetChangeTool(
            analyzer,
            formatter,
        ),
        AnalyzePercentageChangeTool(
            analyzer,
            formatter,
        ),
        AnalyzeExtraordinaryLossTool(
            analyzer,
            formatter,
        ),
    ]

    tool_selector = KeywordAgentToolSelector(
        metric_mapper=metric_mapper,
    )

    financial_agent = FinancialAgent(
        llm_client=llm_client,
        financial_data_repository=financial_data_repository,
        tools=tools,
        prompt_builder=prompt_builder,
        tool_selector=tool_selector,
    )

    return AskQuestionUseCase(financial_agent=financial_agent)
