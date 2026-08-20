import hashlib

from tests.document_pipeline_helpers import (
    create_isolated_document_pipeline,
    source_id_for_content,
)
from tests.document_test_data import VALID_FINANCIAL_DOCUMENT, expected_financial_data


def test_ingestion_produces_deterministic_source_id_for_same_bytes():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    assert pipeline.document_chunk_repository.list_source_ids() == [source_id]

    pipeline.ingest_use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="other-name.txt",
        content_type="text/plain",
    )

    assert pipeline.document_chunk_repository.list_source_ids() == [source_id]


def test_ingestion_preserves_filename_and_content_type_when_provided():

    pipeline = create_isolated_document_pipeline()

    pipeline.ingest_use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    saved_source = pipeline.document_chunk_repository.saved_sources[-1]

    assert saved_source.filename == "statement.txt"
    assert saved_source.content_type == "text/plain"


def test_ingestion_preserves_single_page_boundary_for_text_document():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    chunks = pipeline.document_chunk_repository.get_chunks_by_source(source_id)

    assert len(chunks) >= 1
    assert all(chunk.page_number == 1 for chunk in chunks)
    assert all(chunk.source_id == source_id for chunk in chunks)


def test_ingestion_produces_deterministic_chunk_ids():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    chunks = pipeline.document_chunk_repository.get_chunks_by_source(source_id)

    for chunk_index, chunk in enumerate(chunks):
        assert chunk.chunk_id == f"{source_id}:1:{chunk_index}"


def test_ingestion_stores_chunks_and_embeddings_with_matching_ids():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    chunks = pipeline.document_chunk_repository.get_chunks_by_source(source_id)
    embeddings = pipeline.chunk_embedding_repository.get_embeddings_by_source(
        source_id
    )

    assert len(chunks) >= 1
    assert len(embeddings) == len(chunks)

    for chunk, embedding in zip(chunks, embeddings):
        assert embedding.chunk_id == chunk.chunk_id
        assert embedding.dimensions == len(embedding.vector)
        assert embedding.dimensions == pipeline.embedding_provider.dimensions
        assert embedding.model_name == pipeline.embedding_provider.model_name
        assert (
            pipeline.chunk_embedding_repository.get_embedding_by_chunk_id(
                chunk.chunk_id
            )
            == embedding
        )


def test_ingestion_still_maps_financial_data_correctly():

    pipeline = create_isolated_document_pipeline()
    expected = expected_financial_data()

    result = pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    assert result.current_assets == expected["current_assets"]
    assert result.current_liabilities == expected["current_liabilities"]
    assert result.net_assets_beginning == expected["net_assets_beginning"]
    assert result.net_assets_end == expected["net_assets_end"]
    assert result.change_in_net_assets == expected["change_in_net_assets"]
    assert result.extraordinary_loss == expected["extraordinary_loss"]


def test_repeated_ingestion_produces_identical_embeddings():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)
    first_embeddings = pipeline.chunk_embedding_repository.get_embeddings_by_source(
        source_id
    )

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)
    second_embeddings = pipeline.chunk_embedding_repository.get_embeddings_by_source(
        source_id
    )

    assert [embedding.vector for embedding in first_embeddings] == [
        embedding.vector for embedding in second_embeddings
    ]
