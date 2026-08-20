from app.domain.entities.chunk_embedding import ChunkEmbedding
from app.infrastructure.repositories.in_memory_chunk_embedding_repository import (
    InMemoryChunkEmbeddingRepository,
)


def create_embedding(
    *,
    chunk_id: str = "source-1:1:0",
    vector: tuple[float, ...] = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8),
):

    return ChunkEmbedding(
        chunk_id=chunk_id,
        vector=vector,
        dimensions=8,
        model_name="fake-deterministic-v1",
    )


def test_repository_saves_and_returns_embeddings_by_source():

    repository = InMemoryChunkEmbeddingRepository()
    embeddings = [
        create_embedding(chunk_id="source-1:1:0"),
        create_embedding(chunk_id="source-1:1:1"),
    ]

    repository.save_embeddings("source-1", embeddings)

    assert repository.get_embeddings_by_source("source-1") == embeddings


def test_repository_returns_embedding_by_chunk_id():

    repository = InMemoryChunkEmbeddingRepository()
    embedding = create_embedding(chunk_id="source-1:1:0")

    repository.save_embeddings("source-1", [embedding])

    assert repository.get_embedding_by_chunk_id("source-1:1:0") == embedding


def test_repository_returns_empty_list_for_unknown_source():

    repository = InMemoryChunkEmbeddingRepository()

    assert repository.get_embeddings_by_source("missing-source") == []


def test_repository_returns_none_for_unknown_chunk_id():

    repository = InMemoryChunkEmbeddingRepository()

    assert repository.get_embedding_by_chunk_id("missing-chunk") is None


def test_repository_preserves_embedding_order():

    repository = InMemoryChunkEmbeddingRepository()
    embeddings = [
        create_embedding(chunk_id="source-1:1:0"),
        create_embedding(chunk_id="source-1:1:1"),
        create_embedding(chunk_id="source-1:1:2"),
    ]

    repository.save_embeddings("source-1", embeddings)

    assert [
        embedding.chunk_id
        for embedding in repository.get_embeddings_by_source("source-1")
    ] == [
        "source-1:1:0",
        "source-1:1:1",
        "source-1:1:2",
    ]
