from app.domain.entities.financial_data import FinancialData
from app.domain.repositories.financial_data_repository import (
    FinancialDataRepository,
)
from app.domain.services.financial_statement_mapper import (
    FinancialStatementMapper,
)
from app.infrastructure.parsers.document_parser import DocumentParser


class IngestDocumentUseCase:

    def __init__(
        self,
        parser: DocumentParser,
        mapper: FinancialStatementMapper,
        financial_data_repository: FinancialDataRepository,
    ):
        self.parser = parser
        self.mapper = mapper
        self.financial_data_repository = financial_data_repository

    def execute(self, content: bytes) -> FinancialData:

        statement = self.parser.parse(content)

        financial_data = self.mapper.map(statement)

        self.financial_data_repository.save_financial_data(
            financial_data
        )

        return financial_data
