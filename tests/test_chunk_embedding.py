import pytest

from app.domain.entities.chunk_embedding import ChunkEmbedding


def test_chunk_embedding_stores_fields():

    embedding = ChunkEmbedding(
        chunk_id="source-1:1:0",
        vector=(0.1, -0.2, 0.3, -0.4, 0.5, -0.6, 0.7, -0.8),
        dimensions=8,
        model_name="fake-deterministic-v1",
    )

    assert embedding.chunk_id == "source-1:1:0"
    assert embedding.vector == (0.1, -0.2, 0.3, -0.4, 0.5, -0.6, 0.7, -0.8)
    assert embedding.dimensions == 8
    assert embedding.model_name == "fake-deterministic-v1"


def test_chunk_embedding_is_immutable():

    embedding = ChunkEmbedding(
        chunk_id="source-1:1:0",
        vector=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8),
        dimensions=8,
        model_name="fake-deterministic-v1",
    )

    with pytest.raises(AttributeError):
        embedding.chunk_id = "other-id"


def test_chunk_embedding_rejects_mismatched_dimensions():

    with pytest.raises(
        ValueError,
        match="ChunkEmbedding dimensions must match vector length",
    ):
        ChunkEmbedding(
            chunk_id="source-1:1:0",
            vector=(0.1, 0.2, 0.3),
            dimensions=8,
            model_name="fake-deterministic-v1",
        )
