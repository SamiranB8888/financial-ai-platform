from app.application.agent.financial_reasoning_prompt_builder import (
    FinancialReasoningPromptBuilder,
)
from app.domain.entities.financial_question import FinancialQuestion
from app.domain.entities.financial_reasoning_context import (
    FinancialReasoningContext,
)
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)
from app.domain.services.question_metric_mapper import QuestionMetricMapper
from app.domain.repositories.financial_data_repository import (
    FinancialDataRepository,
)
from app.infrastructure.llm.llm_client import LLMClient


class AskQuestionUseCase:



    def __init__(
        self,
        llm_client: LLMClient,
        financial_data_repository: FinancialDataRepository,
        analyzer: FinancialAnalyzer,
        formatter: FinancialResultFormatter,
        metric_mapper: QuestionMetricMapper,
        prompt_builder: FinancialReasoningPromptBuilder,
    ):
        self.llm_client = llm_client
        self.financial_data_repository = financial_data_repository
        self.analyzer = analyzer
        self.formatter = formatter
        self.metric_mapper = metric_mapper
        self.prompt_builder = prompt_builder

    def execute(self, question: str) -> str:

        # 1. Create domain entity
        financial_question = FinancialQuestion(question)

        # 2. Normalize the question
        normalized_question = financial_question.normalized()

        # 3. Map question to a financial metric
        metric = self.metric_mapper.map(normalized_question)

        # 4. Get financial data from repository
        financial_data = (
            self.financial_data_repository.get_financial_data()
        )

        # 5. Analyze the financial metric
        analysis_result = self.analyzer.analyze(
            metric.value,
            financial_data,
        )

        # 6. Format the financial result
        financial_answer = self.formatter.format(
            analysis_result
        )

        # 7. Build grounded reasoning context for the LLM
        reasoning_context = FinancialReasoningContext(
            question=normalized_question,
            metric=metric,
            financial_data=financial_data,
            analysis_result=analysis_result,
            formatted_result=financial_answer,
        )

        prompt = self.prompt_builder.build(reasoning_context)

        # 8. Generate final answer using injected LLM
        return self.llm_client.generate(prompt)

    