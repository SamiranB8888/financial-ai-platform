from app.domain.entities.document_source import DocumentSource
from app.infrastructure.documents.in_memory_document_source_resolver import (
    InMemoryDocumentSourceResolver,
)
from app.infrastructure.repositories.in_memory_document_chunk_repository import (
    InMemoryDocumentChunkRepository,
)
from tests.test_document_chunk_repository import create_chunk, create_source


def test_resolver_returns_none_when_no_sources_exist():

    resolver = InMemoryDocumentSourceResolver(
        InMemoryDocumentChunkRepository()
    )

    assert resolver.resolve_active_source_id() is None


def test_resolver_returns_single_source_id():

    repository = InMemoryDocumentChunkRepository()
    source = create_source(source_id="source-1")
    repository.save_chunks(source, [create_chunk(source_id="source-1")])
    resolver = InMemoryDocumentSourceResolver(repository)

    assert resolver.resolve_active_source_id() == "source-1"


def test_resolver_returns_most_recent_source_id():

    repository = InMemoryDocumentChunkRepository()
    first_source = create_source(source_id="source-1")
    second_source = create_source(source_id="source-2")
    repository.save_chunks(first_source, [create_chunk(source_id="source-1")])
    repository.save_chunks(second_source, [create_chunk(source_id="source-2")])
    resolver = InMemoryDocumentSourceResolver(repository)

    assert resolver.resolve_active_source_id() == "source-2"


def test_repository_list_source_ids_preserves_insertion_order():

    repository = InMemoryDocumentChunkRepository()
    repository.save_chunks(
        create_source(source_id="source-1"),
        [create_chunk(source_id="source-1")],
    )
    repository.save_chunks(
        DocumentSource(
            source_id="source-2",
            filename="second.txt",
            content_type="text/plain",
        ),
        [create_chunk(source_id="source-2")],
    )

    assert repository.list_source_ids() == ["source-1", "source-2"]
