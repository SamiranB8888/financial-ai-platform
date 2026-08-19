from app.application.agent.financial_agent import FinancialAgent


class AskQuestionUseCase:

    def __init__(self, financial_agent: FinancialAgent):
        self.financial_agent = financial_agent

    def execute(self, question: str) -> str:
        return self.financial_agent.run(question)
