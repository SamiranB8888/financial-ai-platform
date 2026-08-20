from app.domain.entities.chunk_embedding import ChunkEmbedding
from app.domain.repositories.chunk_embedding_repository import (
    ChunkEmbeddingRepository,
)


class InMemoryChunkEmbeddingRepository(ChunkEmbeddingRepository):

    def __init__(self):
        self._embeddings_by_source: dict[str, list[ChunkEmbedding]] = {}
        self._embedding_by_chunk_id: dict[str, ChunkEmbedding] = {}

    def save_embeddings(
        self,
        source_id: str,
        embeddings: list[ChunkEmbedding],
    ) -> None:

        self._embeddings_by_source[source_id] = list(embeddings)

        for embedding in embeddings:
            self._embedding_by_chunk_id[embedding.chunk_id] = embedding

    def get_embeddings_by_source(
        self,
        source_id: str,
    ) -> list[ChunkEmbedding]:

        return list(self._embeddings_by_source.get(source_id, []))

    def get_embedding_by_chunk_id(
        self,
        chunk_id: str,
    ) -> ChunkEmbedding | None:

        return self._embedding_by_chunk_id.get(chunk_id)
