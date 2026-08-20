import hashlib

from app.dependencies.documents import (
    chunk_embedding_repository,
    document_chunk_repository,
    embedding_provider,
    get_ingest_document_use_case,
)
from tests.document_test_data import VALID_FINANCIAL_DOCUMENT, expected_financial_data


def test_ingest_document_generates_and_stores_embeddings_for_chunks():

    use_case = get_ingest_document_use_case()
    expected = expected_financial_data()
    source_id = hashlib.sha256(VALID_FINANCIAL_DOCUMENT).hexdigest()

    result = use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    chunks = document_chunk_repository.get_chunks_by_source(source_id)
    embeddings = chunk_embedding_repository.get_embeddings_by_source(source_id)

    assert result.current_assets == expected["current_assets"]
    assert result.current_liabilities == expected["current_liabilities"]
    assert result.net_assets_beginning == expected["net_assets_beginning"]
    assert result.net_assets_end == expected["net_assets_end"]
    assert result.change_in_net_assets == expected["change_in_net_assets"]
    assert result.extraordinary_loss == expected["extraordinary_loss"]
    assert len(chunks) >= 1
    assert len(embeddings) == len(chunks)

    for chunk, embedding in zip(chunks, embeddings):
        assert embedding.chunk_id == chunk.chunk_id
        assert chunk_embedding_repository.get_embedding_by_chunk_id(
            chunk.chunk_id
        ) == embedding
        assert embedding.dimensions == embedding_provider.dimensions
        assert embedding.model_name == embedding_provider.model_name


def test_ingest_document_embeddings_are_deterministic():

    use_case = get_ingest_document_use_case()
    source_id = hashlib.sha256(VALID_FINANCIAL_DOCUMENT).hexdigest()

    use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    first_embeddings = chunk_embedding_repository.get_embeddings_by_source(
        source_id
    )

    use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    second_embeddings = chunk_embedding_repository.get_embeddings_by_source(
        source_id
    )

    assert [embedding.vector for embedding in first_embeddings] == [
        embedding.vector for embedding in second_embeddings
    ]


def test_ingest_document_execute_remains_backward_compatible_without_metadata():

    use_case = get_ingest_document_use_case()
    expected = expected_financial_data()
    source_id = hashlib.sha256(VALID_FINANCIAL_DOCUMENT).hexdigest()

    result = use_case.execute(VALID_FINANCIAL_DOCUMENT)

    chunks = document_chunk_repository.get_chunks_by_source(source_id)
    embeddings = chunk_embedding_repository.get_embeddings_by_source(source_id)

    assert result.current_assets == expected["current_assets"]
    assert result.extraordinary_loss == expected["extraordinary_loss"]
    assert len(chunks) >= 1
    assert len(embeddings) == len(chunks)
