import math

import pytest

from app.domain.entities.chunk_embedding import ChunkEmbedding
from app.domain.entities.vector_search_result import VectorSearchResult
from app.infrastructure.repositories.in_memory_chunk_embedding_repository import (
    InMemoryChunkEmbeddingRepository,
)
from app.infrastructure.vector_search.in_memory_vector_search import (
    InMemoryVectorSearch,
)


def create_embedding(
    *,
    chunk_id: str,
    vector: tuple[float, ...],
    model_name: str = "fake-deterministic-v1",
):

    return ChunkEmbedding(
        chunk_id=chunk_id,
        vector=vector,
        dimensions=len(vector),
        model_name=model_name,
    )


def create_search(
    embeddings: list[ChunkEmbedding],
    *,
    source_id: str = "source-1",
):

    repository = InMemoryChunkEmbeddingRepository()
    repository.save_embeddings(source_id, embeddings)
    return InMemoryVectorSearch(repository)


def test_vector_search_returns_identical_vector_with_similarity_one():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0, 0.0),
            )
        ]
    )

    results = search.search("source-1", (1.0, 0.0, 0.0), top_k=1)

    assert results == [
        VectorSearchResult(chunk_id="source-1:1:0", similarity=1.0)
    ]


def test_vector_search_returns_orthogonal_vectors_with_similarity_zero():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0, 0.0),
            ),
            create_embedding(
                chunk_id="source-1:1:1",
                vector=(0.0, 1.0, 0.0),
            ),
        ]
    )

    results = search.search("source-1", (1.0, 0.0, 0.0), top_k=2)

    assert results[0] == VectorSearchResult(
        chunk_id="source-1:1:0",
        similarity=1.0,
    )
    assert math.isclose(results[1].similarity, 0.0)


def test_vector_search_ranks_results_by_descending_similarity():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0),
            ),
            create_embedding(
                chunk_id="source-1:1:1",
                vector=(0.6, 0.8),
            ),
            create_embedding(
                chunk_id="source-1:1:2",
                vector=(0.0, 1.0),
            ),
        ]
    )

    results = search.search("source-1", (0.6, 0.8), top_k=3)

    assert [result.chunk_id for result in results] == [
        "source-1:1:1",
        "source-1:1:2",
        "source-1:1:0",
    ]
    assert results[0].similarity >= results[1].similarity >= results[2].similarity


def test_vector_search_breaks_ties_by_chunk_id_ascending():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:2",
                vector=(1.0, 0.0),
            ),
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0),
            ),
            create_embedding(
                chunk_id="source-1:1:1",
                vector=(1.0, 0.0),
            ),
        ]
    )

    results = search.search("source-1", (1.0, 0.0), top_k=3)

    assert [result.chunk_id for result in results] == [
        "source-1:1:0",
        "source-1:1:1",
        "source-1:1:2",
    ]
    assert all(math.isclose(result.similarity, 1.0) for result in results)


def test_vector_search_limits_results_to_top_k():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0),
            ),
            create_embedding(
                chunk_id="source-1:1:1",
                vector=(0.8, 0.6),
            ),
            create_embedding(
                chunk_id="source-1:1:2",
                vector=(0.0, 1.0),
            ),
        ]
    )

    results = search.search("source-1", (1.0, 0.0), top_k=2)

    assert len(results) == 2
    assert [result.chunk_id for result in results] == [
        "source-1:1:0",
        "source-1:1:1",
    ]


def test_vector_search_returns_empty_list_for_unknown_source():

    search = create_search([])

    results = search.search("missing-source", (1.0, 0.0), top_k=1)

    assert results == []


def test_vector_search_skips_zero_magnitude_stored_embeddings():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(0.0, 0.0),
            ),
            create_embedding(
                chunk_id="source-1:1:1",
                vector=(1.0, 0.0),
            ),
        ]
    )

    results = search.search("source-1", (1.0, 0.0), top_k=2)

    assert results == [
        VectorSearchResult(chunk_id="source-1:1:1", similarity=1.0)
    ]


def test_vector_search_rejects_empty_query_vector():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0),
            )
        ]
    )

    with pytest.raises(ValueError, match="Query vector must not be empty."):
        search.search("source-1", (), top_k=1)


def test_vector_search_rejects_zero_magnitude_query_vector():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0),
            )
        ]
    )

    with pytest.raises(
        ValueError,
        match="Query vector must not have zero magnitude.",
    ):
        search.search("source-1", (0.0, 0.0), top_k=1)


def test_vector_search_rejects_invalid_top_k():

    search = create_search(
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0),
            )
        ]
    )

    with pytest.raises(ValueError, match="top_k must be at least 1."):
        search.search("source-1", (1.0, 0.0), top_k=0)


def test_vector_search_rejects_dimension_mismatch():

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


def test_vector_search_rejects_mismatched_embedding_dimensions_within_source():

    repository = InMemoryChunkEmbeddingRepository()
    repository.save_embeddings(
        "source-1",
        [
            create_embedding(
                chunk_id="source-1:1:0",
                vector=(1.0, 0.0),
            ),
            create_embedding(
                chunk_id="source-1:1:1",
                vector=(1.0, 0.0, 0.0),
            ),
        ],
    )
    search = InMemoryVectorSearch(repository)

    with pytest.raises(
        ValueError,
        match="Query vector dimensions must match stored embedding dimensions",
    ):
        search.search("source-1", (1.0, 0.0), top_k=1)
