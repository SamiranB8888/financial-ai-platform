from app.domain.entities.document_chunk import DocumentChunk
from app.domain.entities.document_source import DocumentSource
from app.domain.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)


class InMemoryDocumentChunkRepository(DocumentChunkRepository):

    def __init__(self):
        self._sources: dict[str, DocumentSource] = {}
        self._chunks_by_source: dict[str, list[DocumentChunk]] = {}

    def save_chunks(
        self,
        source: DocumentSource,
        chunks: list[DocumentChunk],
    ) -> None:

        self._sources[source.source_id] = source
        self._chunks_by_source[source.source_id] = list(chunks)

    def get_chunks_by_source(self, source_id: str) -> list[DocumentChunk]:

        return list(self._chunks_by_source.get(source_id, []))
