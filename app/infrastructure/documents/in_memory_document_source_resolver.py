from app.domain.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)
from app.domain.services.document_source_resolver import DocumentSourceResolver


class InMemoryDocumentSourceResolver(DocumentSourceResolver):

    def __init__(self, document_chunk_repository: DocumentChunkRepository):
        self._document_chunk_repository = document_chunk_repository

    def resolve_active_source_id(self) -> str | None:

        source_ids = self._document_chunk_repository.list_source_ids()

        if not source_ids:
            return None

        return source_ids[-1]
