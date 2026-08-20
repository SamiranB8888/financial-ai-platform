from app.domain.entities.document_chunk import DocumentChunk
from app.domain.entities.document_source import DocumentSource
from app.infrastructure.repositories.in_memory_document_chunk_repository import (
    InMemoryDocumentChunkRepository,
)


def create_source(source_id: str = "source-1"):

    return DocumentSource(
        source_id=source_id,
        filename="statement.txt",
        content_type="text/plain",
    )


def create_chunk(
    *,
    source_id: str = "source-1",
    page_number: int = 1,
    chunk_index: int = 0,
):

    return DocumentChunk(
        chunk_id=f"{source_id}:{page_number}:{chunk_index}",
        source_id=source_id,
        page_number=page_number,
        chunk_index=chunk_index,
        text=f"chunk-{chunk_index}",
        start_offset=chunk_index * 10,
        end_offset=(chunk_index + 1) * 10,
    )


def test_repository_saves_and_returns_chunks_by_source():

    repository = InMemoryDocumentChunkRepository()
    source = create_source()
    chunks = [create_chunk(chunk_index=0), create_chunk(chunk_index=1)]

    repository.save_chunks(source, chunks)

    assert repository.get_chunks_by_source(source.source_id) == chunks


def test_repository_returns_empty_list_for_unknown_source():

    repository = InMemoryDocumentChunkRepository()

    assert repository.get_chunks_by_source("missing-source") == []
