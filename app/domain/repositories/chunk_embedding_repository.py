from abc import ABC, abstractmethod

from app.domain.entities.chunk_embedding import ChunkEmbedding


class ChunkEmbeddingRepository(ABC):

    @abstractmethod
    def save_embeddings(
        self,
        source_id: str,
        embeddings: list[ChunkEmbedding],
    ) -> None:
        pass

    @abstractmethod
    def get_embeddings_by_source(
        self,
        source_id: str,
    ) -> list[ChunkEmbedding]:
        pass

    @abstractmethod
    def get_embedding_by_chunk_id(
        self,
        chunk_id: str,
    ) -> ChunkEmbedding | None:
        pass
