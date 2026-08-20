import hashlib

from app.domain.entities.document_source import DocumentSource
from app.domain.repositories.financial_data_repository import (
    FinancialDataRepository,
)
from app.domain.repositories.chunk_embedding_repository import (
    ChunkEmbeddingRepository,
)
from app.domain.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)
from app.domain.services.document_chunker import DocumentChunker
from app.domain.services.document_page_extractor import DocumentPageExtractor
from app.domain.services.embedding_provider import EmbeddingProvider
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
        page_extractor: DocumentPageExtractor,
        chunker: DocumentChunker,
        chunk_repository: DocumentChunkRepository,
        embedding_provider: EmbeddingProvider,
        chunk_embedding_repository: ChunkEmbeddingRepository,
    ):
        self.parser = parser
        self.mapper = mapper
        self.financial_data_repository = financial_data_repository
        self.page_extractor = page_extractor
        self.chunker = chunker
        self.chunk_repository = chunk_repository
        self.embedding_provider = embedding_provider
        self.chunk_embedding_repository = chunk_embedding_repository

    def execute(
        self,
        content: bytes,
        filename: str | None = None,
        content_type: str | None = None,
    ):

        statement = self.parser.parse(content)

        financial_data = self.mapper.map(statement)

        self.financial_data_repository.save_financial_data(
            financial_data
        )

        source = self._build_document_source(
            content,
            filename=filename,
            content_type=content_type,
        )
        pages = self.page_extractor.extract(content, source)
        chunks = self.chunker.chunk_pages(pages)
        self.chunk_repository.save_chunks(source, chunks)

        embeddings = self.embedding_provider.embed_chunks(chunks)
        self.chunk_embedding_repository.save_embeddings(
            source.source_id,
            embeddings,
        )

        return financial_data

    def _build_document_source(
        self,
        content: bytes,
        *,
        filename: str | None,
        content_type: str | None,
    ) -> DocumentSource:

        source_id = hashlib.sha256(content).hexdigest()

        return DocumentSource(
            source_id=source_id,
            filename=filename,
            content_type=content_type,
        )
