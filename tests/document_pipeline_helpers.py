import hashlib
from dataclasses import dataclass

from app.application.documents.document_chunk_retriever import (
    DocumentChunkRetriever,
)
from app.application.documents.document_context_retriever import (
    DocumentContextRetriever,
)
from app.application.documents.ingest_document import IngestDocumentUseCase
from app.domain.entities.document_source import DocumentSource
from app.domain.services.document_chunker import DocumentChunker
from app.domain.services.financial_statement_mapper import (
    FinancialStatementMapper,
)
from app.infrastructure.documents.composite_document_page_extractor import (
    CompositeDocumentPageExtractor,
)
from app.infrastructure.documents.in_memory_document_source_resolver import (
    InMemoryDocumentSourceResolver,
)
from app.infrastructure.embeddings.fake_embedding_provider import (
    FakeEmbeddingProvider,
)
from app.infrastructure.parsers.composite_document_parser import (
    CompositeDocumentParser,
)
from app.infrastructure.repositories.in_memory_chunk_embedding_repository import (
    InMemoryChunkEmbeddingRepository,
)
from app.infrastructure.repositories.in_memory_document_chunk_repository import (
    InMemoryDocumentChunkRepository,
)
from app.infrastructure.vector_search.in_memory_vector_search import (
    InMemoryVectorSearch,
)


class RecordingDocumentChunkRepository(InMemoryDocumentChunkRepository):

    def __init__(self):
        super().__init__()
        self.saved_sources: list[DocumentSource] = []

    def save_chunks(self, source, chunks):
        self.saved_sources.append(source)
        return super().save_chunks(source, chunks)


@dataclass
class IsolatedDocumentPipeline:
    financial_data_repository: object
    document_chunk_repository: RecordingDocumentChunkRepository
    chunk_embedding_repository: InMemoryChunkEmbeddingRepository
    embedding_provider: FakeEmbeddingProvider
    ingest_use_case: IngestDocumentUseCase
    document_chunk_retriever: DocumentChunkRetriever
    document_context_retriever: DocumentContextRetriever


def create_isolated_document_pipeline() -> IsolatedDocumentPipeline:

    from app.infrastructure.repositories.financial_data_repository import (
        InMemoryFinancialDataRepository,
    )

    financial_data_repository = InMemoryFinancialDataRepository()
    document_chunk_repository = RecordingDocumentChunkRepository()
    chunk_embedding_repository = InMemoryChunkEmbeddingRepository()
    embedding_provider = FakeEmbeddingProvider()

    ingest_use_case = IngestDocumentUseCase(
        parser=CompositeDocumentParser(),
        mapper=FinancialStatementMapper(),
        financial_data_repository=financial_data_repository,
        page_extractor=CompositeDocumentPageExtractor(),
        chunker=DocumentChunker(),
        chunk_repository=document_chunk_repository,
        embedding_provider=embedding_provider,
        chunk_embedding_repository=chunk_embedding_repository,
    )

    document_chunk_retriever = DocumentChunkRetriever(
        embedding_provider=embedding_provider,
        vector_search=InMemoryVectorSearch(chunk_embedding_repository),
        document_chunk_repository=document_chunk_repository,
    )

    document_context_retriever = DocumentContextRetriever(
        document_retriever=document_chunk_retriever,
        source_resolver=InMemoryDocumentSourceResolver(
            document_chunk_repository
        ),
    )

    return IsolatedDocumentPipeline(
        financial_data_repository=financial_data_repository,
        document_chunk_repository=document_chunk_repository,
        chunk_embedding_repository=chunk_embedding_repository,
        embedding_provider=embedding_provider,
        ingest_use_case=ingest_use_case,
        document_chunk_retriever=document_chunk_retriever,
        document_context_retriever=document_context_retriever,
    )


def source_id_for_content(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()
