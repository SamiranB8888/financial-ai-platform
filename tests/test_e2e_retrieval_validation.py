import pytest

from app.application.documents.document_chunk_retriever import (
    DocumentChunkRetriever,
)
from app.application.documents.document_context_retriever import (
    DocumentContextRetriever,
)
from app.domain.entities.chunk_embedding import ChunkEmbedding
from app.domain.exceptions import ChunkNotFoundForRetrievalError
from app.infrastructure.documents.in_memory_document_source_resolver import (
    InMemoryDocumentSourceResolver,
)
from app.infrastructure.vector_search.in_memory_vector_search import (
    InMemoryVectorSearch,
)
from tests.document_pipeline_helpers import (
    create_isolated_document_pipeline,
    source_id_for_content,
)
from tests.document_test_data import VALID_FINANCIAL_DOCUMENT
from tests.test_document_chunk_retriever import (
    TrackingEmbeddingProvider,
    create_chunk,
    create_retriever,
)
from tests.test_in_memory_vector_search import create_embedding, create_search


def test_retrieval_end_to_end_returns_retrieved_chunks_after_ingestion():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    results = pipeline.document_chunk_retriever.retrieve(
        source_id,
        "current_assets: 120000",
        top_k=3,
    )

    assert len(results) >= 1
    assert results[0].source_id == source_id
    assert results[0].page_number == 1
    assert "current_assets: 120000" in results[0].text
    assert results[0].similarity >= results[-1].similarity


def test_retrieval_context_uses_query_text_and_embedding_provider():

    pipeline = create_isolated_document_pipeline()
    tracking_provider = TrackingEmbeddingProvider(pipeline.embedding_provider)

    pipeline.document_chunk_retriever = DocumentChunkRetriever(
        embedding_provider=tracking_provider,
        vector_search=InMemoryVectorSearch(
            pipeline.chunk_embedding_repository
        ),
        document_chunk_repository=pipeline.document_chunk_repository,
    )
    pipeline.document_context_retriever = DocumentContextRetriever(
        document_retriever=pipeline.document_chunk_retriever,
        source_resolver=InMemoryDocumentSourceResolver(
            pipeline.document_chunk_repository
        ),
    )

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    results = pipeline.document_context_retriever.retrieve_for_question(
        "current_assets: 120000",
        top_k=2,
    )

    assert tracking_provider.embed_calls == 1
    assert tracking_provider.last_chunks[0].text == "current_assets: 120000"
    assert len(results) <= 2
    assert results[0].chunk_id
    assert results[0].source_id == source_id_for_content(VALID_FINANCIAL_DOCUMENT)


def test_retrieval_respects_top_k():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    results = pipeline.document_chunk_retriever.retrieve(
        source_id,
        "current_assets: 120000",
        top_k=1,
    )

    assert len(results) == 1


def test_retrieval_is_deterministic_for_repeated_calls():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    first = pipeline.document_chunk_retriever.retrieve(
        source_id,
        "current_assets: 120000",
        top_k=3,
    )
    second = pipeline.document_chunk_retriever.retrieve(
        source_id,
        "current_assets: 120000",
        top_k=3,
    )

    assert first == second


def test_context_retrieval_returns_empty_list_without_active_source():

    pipeline = create_isolated_document_pipeline()

    results = pipeline.document_context_retriever.retrieve_for_question(
        "current_assets: 120000",
        top_k=3,
    )

    assert results == []


def test_context_retrieval_returns_empty_list_for_unknown_source():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    results = pipeline.document_chunk_retriever.retrieve(
        "missing-source",
        "current_assets: 120000",
        top_k=3,
    )

    assert results == []
    assert source_id != "missing-source"


def test_vector_search_dimension_mismatch_raises_value_error():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0, 0.0),
            )
        ]
    )

    with pytest.raises(
        ValueError,
        match="Query vector dimensions must match stored embedding dimensions",
    ):
        search.search("source-1", (1.0, 0.0), top_k=1)


def test_vector_search_rejects_empty_query_vector():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0, 0.0),
            )
        ]
    )

    with pytest.raises(ValueError, match="Query vector must not be empty."):
        search.search("source-1", (), top_k=1)


def test_retrieval_raises_chunk_not_found_for_orphan_embedding():

    source_id = "source-1"
    chunks = [create_chunk(source_id=source_id, chunk_index=0, text="known chunk")]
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
