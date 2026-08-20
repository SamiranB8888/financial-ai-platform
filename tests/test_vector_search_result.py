import pytest

from app.domain.entities.vector_search_result import VectorSearchResult


def test_vector_search_result_stores_fields():

    result = VectorSearchResult(
        chunk_id="source-1:1:0",
        similarity=0.95,
    )

    assert result.chunk_id == "source-1:1:0"
    assert result.similarity == 0.95


def test_vector_search_result_is_immutable():

    result = VectorSearchResult(
        chunk_id="source-1:1:0",
        similarity=0.95,
    )

    with pytest.raises(AttributeError):
        result.chunk_id = "other-id"
