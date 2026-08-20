from app.domain.entities.document_chunk import DocumentChunk
from app.domain.entities.document_source import DocumentSource
from app.domain.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)


class InMemoryDocumentChunkRepository(DocumentChunkRepository):

    def __init__(self):
        self._sources: dict[str, DocumentSource] = {}
        self._chunks_by_source: dict[str, list[DocumentChunk]] = {}
        self._source_ids_in_order: list[str] = []

    def save_chunks(
        self,
        source: DocumentSource,
        chunks: list[DocumentChunk],
    ) -> None:

        self._sources[source.source_id] = source
        self._chunks_by_source[source.source_id] = list(chunks)

        if source.source_id not in self._source_ids_in_order:
            self._source_ids_in_order.append(source.source_id)

    def get_chunks_by_source(self, source_id: str) -> list[DocumentChunk]:

        return list(self._chunks_by_source.get(source_id, []))

    def list_source_ids(self) -> list[str]:

        return list(self._source_ids_in_order)
