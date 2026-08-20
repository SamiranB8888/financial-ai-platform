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
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_evidence_builder import (
    FinancialEvidenceBuilder,
)
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)
from app.domain.services.financial_trend_analyzer import FinancialTrendAnalyzer
from app.domain.services.financial_trend_result_formatter import (
    FinancialTrendResultFormatter,
)
from app.infrastructure.llm.fake_llm_client import FakeLLMClient
from app.infrastructure.repositories.financial_data_repository import (
    InMemoryFinancialDataRepository,
)


financial_data_repository = InMemoryFinancialDataRepository()


def get_ask_question_use_case() -> AskQuestionUseCase:

    from app.dependencies.documents import document_context_retriever

    llm_client = FakeLLMClient()

    analyzer = FinancialAnalyzer()

    formatter = FinancialResultFormatter()

    trend_analyzer = FinancialTrendAnalyzer()

    trend_formatter = FinancialTrendResultFormatter()

    prompt_builder = FinancialReasoningPromptBuilder()

    evidence_builder = FinancialEvidenceBuilder()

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
        AnalyzeFinancialTrendTool(
            trend_analyzer,
            trend_formatter,
        ),
    ]

    tool_selector = KeywordAgentToolSelector()

    financial_agent = FinancialAgent(
        llm_client=llm_client,
        financial_data_repository=financial_data_repository,
        tools=tools,
        prompt_builder=prompt_builder,
        tool_selector=tool_selector,
        evidence_builder=evidence_builder,
        document_context_retriever=document_context_retriever,
        retrieval_top_k=3,
    )

    return AskQuestionUseCase(financial_agent=financial_agent)
