from abc import ABC, abstractmethod

from app.domain.entities.chunk_embedding import ChunkEmbedding
from app.domain.entities.document_chunk import DocumentChunk


class EmbeddingProvider(ABC):

    @property
    @abstractmethod
    def model_name(self) -> str:
        pass

    @property
    @abstractmethod
    def dimensions(self) -> int:
        pass

    @abstractmethod
    def embed_chunks(
        self,
        chunks: list[DocumentChunk],
    ) -> list[ChunkEmbedding]:
        pass
