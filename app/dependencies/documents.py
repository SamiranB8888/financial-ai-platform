from app.application.documents.document_chunk_retriever import (
    DocumentChunkRetriever,
)
from app.application.documents.document_context_retriever import (
    DocumentContextRetriever,
)
from app.application.documents.ingest_document import IngestDocumentUseCase
from app.dependencies.agent import financial_data_repository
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
from app.infrastructure.parsers.composite_document_parser import (
    CompositeDocumentParser,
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
from app.infrastructure.vector_search.in_memory_vector_search import (
    InMemoryVectorSearch,
)


document_chunk_repository = InMemoryDocumentChunkRepository()
chunk_embedding_repository = InMemoryChunkEmbeddingRepository()
embedding_provider = FakeEmbeddingProvider()
document_chunk_retriever = DocumentChunkRetriever(
    embedding_provider=embedding_provider,
    vector_search=InMemoryVectorSearch(chunk_embedding_repository),
    document_chunk_repository=document_chunk_repository,
)
document_source_resolver = InMemoryDocumentSourceResolver(
    document_chunk_repository
)
document_context_retriever = DocumentContextRetriever(
    document_retriever=document_chunk_retriever,
    source_resolver=document_source_resolver,
)


def get_ingest_document_use_case() -> IngestDocumentUseCase:

    parser = CompositeDocumentParser()

    mapper = FinancialStatementMapper()

    page_extractor = CompositeDocumentPageExtractor()

    chunker = DocumentChunker()

    return IngestDocumentUseCase(
        parser=parser,
        mapper=mapper,
        financial_data_repository=financial_data_repository,
        page_extractor=page_extractor,
        chunker=chunker,
        chunk_repository=document_chunk_repository,
        embedding_provider=embedding_provider,
        chunk_embedding_repository=chunk_embedding_repository,
    )
