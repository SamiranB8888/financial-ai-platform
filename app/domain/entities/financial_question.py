class FinancialQuestion:

    def __init__(self, question: str):

        if not question or not question.strip():
            
            from app.domain.exceptions import InvalidFinancialQuestion

            raise InvalidFinancialQuestion("Financial question cannot be empty.")

        self.question = question.strip()

    def normalized(self) -> str:
        return self.question.lower()