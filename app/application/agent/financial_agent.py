from app.application.agent.agent_tool import AgentTool
from app.application.agent.agent_tool_selector import AgentToolSelector
from app.application.agent.financial_reasoning_prompt_builder import (
    FinancialReasoningPromptBuilder,
)
from app.domain.entities.financial_question import FinancialQuestion
from app.domain.entities.financial_reasoning_context import (
    FinancialReasoningContext,
)
from app.domain.repositories.financial_data_repository import (
    FinancialDataRepository,
)
from app.domain.services.financial_evidence_builder import (
    FinancialEvidenceBuilder,
)
from app.infrastructure.llm.llm_client import LLMClient


class FinancialAgent:

    def __init__(
        self,
        llm_client: LLMClient,
        financial_data_repository: FinancialDataRepository,
        tools: list[AgentTool],
        prompt_builder: FinancialReasoningPromptBuilder,
        tool_selector: AgentToolSelector,
        evidence_builder: FinancialEvidenceBuilder,
    ):
        self.llm_client = llm_client
        self.financial_data_repository = financial_data_repository
        self.tools = {tool.name: tool for tool in tools}
        self.prompt_builder = prompt_builder
        self.tool_selector = tool_selector
        self.evidence_builder = evidence_builder

    def run(self, question: str) -> str:

        financial_question = FinancialQuestion(question)
        normalized_question = financial_question.normalized()

        selected_tools = self.tool_selector.select(
            normalized_question,
            self.tools,
        )

        financial_data = self.financial_data_repository.get_financial_data()

        evidence = self.evidence_builder.build(financial_data)

        tool_results = []
        executed_tool_names = set()

        for tool in selected_tools:
            if tool.name in executed_tool_names:
                continue

            executed_tool_names.add(tool.name)
            tool_results.append(tool.execute(financial_data))

        reasoning_context = FinancialReasoningContext(
            question=normalized_question,
            financial_data=financial_data,
            analysis_results=[
                result.analysis_result for result in tool_results
            ],
            formatted_results=[
                result.formatted_result for result in tool_results
            ],
            evidence=evidence,
        )

        prompt = self.prompt_builder.build(reasoning_context)

        return self.llm_client.generate(prompt)
