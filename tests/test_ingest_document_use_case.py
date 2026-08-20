import pytest

from app.application.documents.ingest_document import IngestDocumentUseCase
from app.domain.entities.document_page import DocumentPage
from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_statement import FinancialStatement
from app.domain.services.document_chunker import DocumentChunker
from app.domain.services.financial_statement_mapper import (
    FinancialStatementMapper,
)
from app.infrastructure.embeddings.fake_embedding_provider import (
    FakeEmbeddingProvider,
)
from app.infrastructure.repositories.in_memory_chunk_embedding_repository import (
    InMemoryChunkEmbeddingRepository,
)
from app.infrastructure.repositories.in_memory_document_chunk_repository import (
    InMemoryDocumentChunkRepository,
)


class FakeDocumentParser:

    def __init__(self, statement: FinancialStatement):
        self.statement = statement
        self.last_content = None

    def parse(self, content: bytes) -> FinancialStatement:
        self.last_content = content
        return self.statement


class FakeFinancialDataRepository:

    def __init__(self):
        self.saved_data = None

    def get_financial_data(self):
        return self.saved_data

    def save_financial_data(self, data: FinancialData) -> None:
        self.saved_data = data


def create_complete_statement() -> FinancialStatement:
    return FinancialStatement(
        revenue=500000,
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=-3126,
    )


class FakeDocumentPageExtractor:

    def extract(self, content: bytes, source):
        return [
            DocumentPage(
                source_id=source.source_id,
                page_number=1,
                text=content.decode("utf-8", errors="replace"),
            )
        ]


def create_use_case(
    parser,
    repository,
    chunk_repository=None,
    chunk_embedding_repository=None,
    embedding_provider=None,
):

    if chunk_repository is None:
        chunk_repository = InMemoryDocumentChunkRepository()

    if chunk_embedding_repository is None:
        chunk_embedding_repository = InMemoryChunkEmbeddingRepository()

    if embedding_provider is None:
        embedding_provider = FakeEmbeddingProvider()

    return IngestDocumentUseCase(
        parser=parser,
        mapper=FinancialStatementMapper(),
        financial_data_repository=repository,
        page_extractor=FakeDocumentPageExtractor(),
        chunker=DocumentChunker(),
        chunk_repository=chunk_repository,
        embedding_provider=embedding_provider,
        chunk_embedding_repository=chunk_embedding_repository,
    )


def test_ingest_document_parses_maps_saves_and_returns_financial_data():

    content = b"sample document content"
    parser = FakeDocumentParser(create_complete_statement())
    repository = FakeFinancialDataRepository()

    use_case = create_use_case(parser, repository)

    result = use_case.execute(content)

    assert result.current_assets == 85718
    assert result.current_liabilities == 2577
    assert result.net_assets_beginning == 100000
    assert result.net_assets_end == 270984
    assert result.change_in_net_assets == 170984
    assert result.extraordinary_loss == -3126


def test_ingest_document_calls_parser():

    content = b"sample document content"
    parser = FakeDocumentParser(create_complete_statement())
    repository = FakeFinancialDataRepository()

    use_case = create_use_case(parser, repository)

    use_case.execute(content)

    assert parser.last_content == content


def test_ingest_document_saves_mapped_financial_data_to_repository():

    content = b"sample document content"
    parser = FakeDocumentParser(create_complete_statement())
    repository = FakeFinancialDataRepository()

    use_case = create_use_case(parser, repository)

    result = use_case.execute(content)

    assert repository.saved_data is result
    assert repository.saved_data.current_assets == 85718
    assert repository.saved_data.extraordinary_loss == -3126


def test_ingest_document_propagates_parser_errors():

    class FailingDocumentParser:

        def parse(self, content: bytes) -> FinancialStatement:
            raise ValueError("Document content cannot be empty.")

    repository = FakeFinancialDataRepository()
    use_case = create_use_case(FailingDocumentParser(), repository)

    with pytest.raises(
        ValueError,
        match="Document content cannot be empty.",
    ):
        use_case.execute(b"")


def test_ingest_document_propagates_mapper_errors():

    class FakeDocumentParserWithIncompleteStatement:

        def parse(self, content: bytes) -> FinancialStatement:
            return FinancialStatement(
                current_assets=85718,
                current_liabilities=2577,
            )

    repository = FakeFinancialDataRepository()
    use_case = create_use_case(
        FakeDocumentParserWithIncompleteStatement(),
        repository,
    )

    with pytest.raises(
        ValueError,
        match="FinancialStatement is missing required fields:",
    ):
        use_case.execute(b"sample document content")

    assert repository.saved_data is None
