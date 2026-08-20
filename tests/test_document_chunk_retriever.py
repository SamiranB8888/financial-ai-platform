import hashlib

import pytest

from app.application.documents.document_chunk_retriever import (
    DocumentChunkRetriever,
)
from app.domain.entities.chunk_embedding import ChunkEmbedding
from app.domain.entities.document_chunk import DocumentChunk
from app.domain.entities.document_source import DocumentSource
from app.domain.entities.retrieved_chunk import RetrievedChunk
from app.domain.exceptions import ChunkNotFoundForRetrievalError
from app.domain.services.embedding_provider import EmbeddingProvider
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


class TrackingEmbeddingProvider(EmbeddingProvider):

    def __init__(self, delegate: EmbeddingProvider):
        self._delegate = delegate
        self.embed_calls = 0
        self.last_chunks = None

    @property
    def model_name(self) -> str:
        return self._delegate.model_name

    @property
    def dimensions(self) -> int:
        return self._delegate.dimensions

    def embed_chunks(self, chunks):
        self.embed_calls += 1
        self.last_chunks = list(chunks)
        return self._delegate.embed_chunks(chunks)


def create_chunk(
    *,
    source_id: str = "source-1",
    page_number: int = 1,
    chunk_index: int = 0,
    text: str,
):

    return DocumentChunk(
        chunk_id=f"{source_id}:{page_number}:{chunk_index}",
        source_id=source_id,
        page_number=page_number,
        chunk_index=chunk_index,
        text=text,
        start_offset=0,
        end_offset=len(text),
    )


def create_retriever(
    *,
    source_id: str = "source-1",
    chunks: list[DocumentChunk],
    extra_embeddings: list[ChunkEmbedding] | None = None,
    embedding_provider: EmbeddingProvider | None = None,
):

    chunk_repository = InMemoryDocumentChunkRepository()
    embedding_repository = InMemoryChunkEmbeddingRepository()
    delegate = FakeEmbeddingProvider()
    provider = embedding_provider or TrackingEmbeddingProvider(delegate)

    source = DocumentSource(
        source_id=source_id,
        filename="statement.txt",
        content_type="text/plain",
    )
    chunk_repository.save_chunks(source, chunks)

    embeddings = delegate.embed_chunks(chunks)
    if extra_embeddings is not None:
        embeddings = embeddings + extra_embeddings

    embedding_repository.save_embeddings(source_id, embeddings)

    retriever = DocumentChunkRetriever(
        embedding_provider=provider,
        vector_search=InMemoryVectorSearch(embedding_repository),
        document_chunk_repository=chunk_repository,
    )

    return retriever, provider, chunk_repository, embedding_repository


def test_retriever_returns_relevant_chunks_for_matching_query():

    source_id = "source-1"
    chunks = [
        create_chunk(
            source_id=source_id,
            chunk_index=0,
            text="current_assets: 120000",
        ),
        create_chunk(
            source_id=source_id,
            chunk_index=1,
            text="extraordinary_loss: -5000",
        ),
    ]
    retriever, _, _, _ = create_retriever(source_id=source_id, chunks=chunks)

    results = retriever.retrieve(
        source_id,
        "current_assets: 120000",
        top_k=2,
    )

    assert len(results) >= 1
    assert results[0].chunk_id == f"{source_id}:1:0"
    assert results[0].text == "current_assets: 120000"
    assert results[0].source_id == source_id
    assert results[0].page_number == 1


def test_retriever_preserves_similarity_ordering():

    source_id = "source-1"
    chunks = [
        create_chunk(
            source_id=source_id,
            chunk_index=0,
            text="alpha revenue growth",
        ),
        create_chunk(
            source_id=source_id,
            chunk_index=1,
            text="beta revenue growth",
        ),
        create_chunk(
            source_id=source_id,
            chunk_index=2,
            text="unrelated liabilities section",
        ),
    ]
    retriever, _, _, _ = create_retriever(source_id=source_id, chunks=chunks)

    results = retriever.retrieve(
        source_id,
        "alpha revenue growth",
        top_k=3,
    )

    assert len(results) == 3
    assert results[0].chunk_id == f"{source_id}:1:0"
    assert results[0].similarity >= results[1].similarity >= results[2].similarity


def test_retriever_respects_top_k():

    source_id = "source-1"
    chunks = [
        create_chunk(
            source_id=source_id,
            chunk_index=index,
            text=f"chunk text {index}",
        )
        for index in range(4)
    ]
    retriever, _, _, _ = create_retriever(source_id=source_id, chunks=chunks)

    results = retriever.retrieve(source_id, "chunk text 0", top_k=2)

    assert len(results) == 2


def test_retriever_returns_empty_list_for_unknown_source():

    source_id = "source-1"
    chunks = [
        create_chunk(
            source_id=source_id,
            chunk_index=0,
            text="known chunk",
        )
    ]
    retriever, provider, _, _ = create_retriever(source_id=source_id, chunks=chunks)

    results = retriever.retrieve("missing-source", "known chunk", top_k=1)

    assert results == []
    assert provider.embed_calls == 1


def test_retriever_raises_when_vector_search_result_has_missing_chunk():

    source_id = "source-1"
    chunks = [
        create_chunk(
            source_id=source_id,
            chunk_index=0,
            text="known chunk",
        )
    ]
    orphan_embedding = ChunkEmbedding(
        chunk_id=f"{source_id}:1:99",
        vector=(1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
        dimensions=8,
        model_name="fake-deterministic-v1",
    )
    retriever, _, _, _ = create_retriever(
        source_id=source_id,
        chunks=chunks,
        extra_embeddings=[orphan_embedding],
    )

    with pytest.raises(
        ChunkNotFoundForRetrievalError,
        match="No document chunk found for vector search result",
    ):
        retriever.retrieve(source_id, "known chunk", top_k=5)


def test_retriever_invokes_embedding_provider_for_query_text():

    source_id = "source-1"
    chunks = [
        create_chunk(
            source_id=source_id,
            chunk_index=0,
            text="known chunk",
        )
    ]
    retriever, provider, _, _ = create_retriever(source_id=source_id, chunks=chunks)

    retriever.retrieve(source_id, "query about assets", top_k=1)

    assert provider.embed_calls == 1
    assert provider.last_chunks[0].text == "query about assets"
    assert provider.last_chunks[0].source_id == source_id
    assert provider.last_chunks[0].chunk_id == f"{source_id}:query:0"


def test_retriever_uses_correct_source_and_chunk_ids_from_repositories():

    source_id = "source-abc"
    chunks = [
        create_chunk(
            source_id=source_id,
            page_number=2,
            chunk_index=3,
            text="target chunk text",
        )
    ]
    retriever, _, chunk_repository, embedding_repository = create_retriever(
        source_id=source_id,
        chunks=chunks,
    )

    results = retriever.retrieve(source_id, "target chunk text", top_k=1)

    stored_chunks = chunk_repository.get_chunks_by_source(source_id)
    stored_embeddings = embedding_repository.get_embeddings_by_source(source_id)

    assert stored_chunks[0].chunk_id == f"{source_id}:2:3"
    assert stored_embeddings[0].chunk_id == f"{source_id}:2:3"
    assert results[0].chunk_id == f"{source_id}:2:3"
    assert results[0].source_id == source_id
    assert results[0].page_number == 2
    assert results[0].text == "target chunk text"


def test_retriever_is_deterministic_with_fake_embedding_provider():

    source_id = "source-1"
    chunks = [
        create_chunk(
            source_id=source_id,
            chunk_index=0,
            text="deterministic chunk",
        ),
        create_chunk(
            source_id=source_id,
            chunk_index=1,
            text="other chunk",
        ),
    ]
    retriever, _, _, _ = create_retriever(source_id=source_id, chunks=chunks)

    first = retriever.retrieve(source_id, "deterministic chunk", top_k=2)
    second = retriever.retrieve(source_id, "deterministic chunk", top_k=2)

    assert first == second


def test_retriever_end_to_end_with_ingested_document_data():

    from app.dependencies.documents import (
        chunk_embedding_repository,
        document_chunk_repository,
        embedding_provider,
        get_ingest_document_use_case,
    )
    from tests.document_test_data import VALID_FINANCIAL_DOCUMENT

    ingest_use_case = get_ingest_document_use_case()
    source_id = hashlib.sha256(VALID_FINANCIAL_DOCUMENT).hexdigest()
    ingest_use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    retriever = DocumentChunkRetriever(
        embedding_provider=embedding_provider,
        vector_search=InMemoryVectorSearch(chunk_embedding_repository),
        document_chunk_repository=document_chunk_repository,
    )

    results = retriever.retrieve(
        source_id,
        "current_assets: 120000",
        top_k=3,
    )

    assert len(results) >= 1
    assert isinstance(results[0], RetrievedChunk)
    assert results[0].source_id == source_id
    assert "current_assets: 120000" in results[0].text
    assert results[0].similarity >= results[-1].similarity
