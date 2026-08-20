import hashlib

from app.domain.entities.chunk_embedding import ChunkEmbedding
from app.domain.entities.document_chunk import DocumentChunk
from app.domain.services.embedding_provider import EmbeddingProvider


class FakeEmbeddingProvider(EmbeddingProvider):

    _MODEL_NAME = "fake-deterministic-v1"
    _DIMENSIONS = 8

    @property
    def model_name(self) -> str:
        return self._MODEL_NAME

    @property
    def dimensions(self) -> int:
        return self._DIMENSIONS

    def embed_chunks(
        self,
        chunks: list[DocumentChunk],
    ) -> list[ChunkEmbedding]:

        if not chunks:
            return []

        return [
            ChunkEmbedding(
                chunk_id=chunk.chunk_id,
                vector=self._text_to_vector(chunk.text),
                dimensions=self._DIMENSIONS,
                model_name=self._MODEL_NAME,
            )
            for chunk in chunks
        ]

    def _text_to_vector(self, text: str) -> tuple[float, ...]:

        digest = hashlib.sha256(text.encode("utf-8")).digest()
        vector: list[float] = []

        for index in range(self._DIMENSIONS):
            start = index * 4
            value = int.from_bytes(digest[start : start + 4], "big")
            normalized = (value / (2**32 - 1)) * 2 - 1
            vector.append(normalized)

        return tuple(vector)
