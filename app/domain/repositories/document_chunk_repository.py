from abc import ABC, abstractmethod

from app.domain.entities.document_chunk import DocumentChunk
from app.domain.entities.document_source import DocumentSource


class DocumentChunkRepository(ABC):

    @abstractmethod
    def save_chunks(
        self,
        source: DocumentSource,
        chunks: list[DocumentChunk],
    ) -> None:
        pass

    @abstractmethod
    def get_chunks_by_source(self, source_id: str) -> list[DocumentChunk]:
        pass

    @abstractmethod
    def list_source_ids(self) -> list[str]:
        pass
