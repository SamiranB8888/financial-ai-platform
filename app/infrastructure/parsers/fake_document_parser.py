from app.domain.entities.financial_statement import FinancialStatement
from app.infrastructure.parsers.document_parser import DocumentParser


class FakeDocumentParser(DocumentParser):

    def parse(self, content: bytes) -> FinancialStatement:
        return FinancialStatement(
            revenue=500000,
            current_assets=85718,
            current_liabilities=2577,
            net_assets_beginning=100000,
            net_assets_end=270984,
            change_in_net_assets=170984,
            extraordinary_loss=-3126,
        )
