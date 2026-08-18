from app.application.agent.ask_question import AskQuestionUseCase
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)
from app.domain.services.question_metric_mapper import QuestionMetricMapper
from app.infrastructure.llm.fake_llm_client import FakeLLMClient
from app.infrastructure.repositories.financial_data_repository import (
    InMemoryFinancialDataRepository,
)


def get_ask_question_use_case() -> AskQuestionUseCase:

    llm_client = FakeLLMClient()

    financial_data_repository = InMemoryFinancialDataRepository()

    analyzer = FinancialAnalyzer()

    formatter = FinancialResultFormatter()

    metric_mapper = QuestionMetricMapper()

    return AskQuestionUseCase(
        llm_client=llm_client,
        financial_data_repository=financial_data_repository,
        analyzer=analyzer,
        formatter=formatter,
        metric_mapper=metric_mapper,
    )
