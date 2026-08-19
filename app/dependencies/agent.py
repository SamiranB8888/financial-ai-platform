from app.application.agent.ask_question import AskQuestionUseCase
from app.application.agent.financial_reasoning_prompt_builder import (
    FinancialReasoningPromptBuilder,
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

    return AskQuestionUseCase(
        llm_client=llm_client,
        financial_data_repository=financial_data_repository,
        analyzer=analyzer,
        formatter=formatter,
        metric_mapper=metric_mapper,
        prompt_builder=prompt_builder,
    )
