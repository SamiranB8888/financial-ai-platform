import pytest

from app.domain.entities.retrieved_chunk import RetrievedChunk


def test_retrieved_chunk_stores_fields():

    result = RetrievedChunk(
        chunk_id="source-1:1:0",
        source_id="source-1",
        page_number=1,
        text="chunk text",
        similarity=0.92,
    )

    assert result.chunk_id == "source-1:1:0"
    assert result.source_id == "source-1"
    assert result.page_number == 1
    assert result.text == "chunk text"
    assert result.similarity == 0.92


def test_retrieved_chunk_is_immutable():

    result = RetrievedChunk(
        chunk_id="source-1:1:0",
        source_id="source-1",
        page_number=1,
        text="chunk text",
        similarity=0.92,
    )

    with pytest.raises(AttributeError):
        result.chunk_id = "other-id"
