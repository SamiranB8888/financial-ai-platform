from app.application.documents.ingest_document import IngestDocumentUseCase
from app.dependencies.agent import financial_data_repository
from app.domain.services.financial_statement_mapper import (
    FinancialStatementMapper,
)
from app.infrastructure.parsers.composite_document_parser import (
    CompositeDocumentParser,
)


def get_ingest_document_use_case() -> IngestDocumentUseCase:

    parser = CompositeDocumentParser()

    mapper = FinancialStatementMapper()

    return IngestDocumentUseCase(
        parser=parser,
        mapper=mapper,
        financial_data_repository=financial_data_repository,
    )
