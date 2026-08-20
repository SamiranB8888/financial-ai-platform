import math

from app.domain.entities.chunk_embedding import ChunkEmbedding
from app.domain.entities.vector_search_result import VectorSearchResult
from app.domain.repositories.chunk_embedding_repository import (
    ChunkEmbeddingRepository,
)
from app.domain.services.vector_search import VectorSearch


class InMemoryVectorSearch(VectorSearch):

    def __init__(self, chunk_embedding_repository: ChunkEmbeddingRepository):
        self._chunk_embedding_repository = chunk_embedding_repository

    def search(
        self,
        source_id: str,
        query_vector: tuple[float, ...],
        top_k: int,
    ) -> list[VectorSearchResult]:

        self._validate_query_vector(query_vector)
        self._validate_top_k(top_k)

        embeddings = self._chunk_embedding_repository.get_embeddings_by_source(
            source_id
        )

        if not embeddings:
            return []

        self._validate_query_dimensions(query_vector, embeddings[0].dimensions)

        scored_results: list[VectorSearchResult] = []

        for embedding in embeddings:
            if embedding.dimensions != len(query_vector):
                raise ValueError(
                    "Query vector dimensions must match stored embedding dimensions: "
                    f"query={len(query_vector)}, embedding={embedding.dimensions}"
                )

            if self._is_zero_magnitude(embedding.vector):
                continue

            similarity = self._cosine_similarity(query_vector, embedding.vector)
            scored_results.append(
                VectorSearchResult(
                    chunk_id=embedding.chunk_id,
                    similarity=similarity,
                )
            )

        scored_results.sort(
            key=lambda result: (-result.similarity, result.chunk_id)
        )

        return scored_results[:top_k]

    def _validate_query_vector(self, query_vector: tuple[float, ...]) -> None:

        if not query_vector:
            raise ValueError("Query vector must not be empty.")

        if self._is_zero_magnitude(query_vector):
            raise ValueError("Query vector must not have zero magnitude.")

    def _validate_top_k(self, top_k: int) -> None:

        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

    def _validate_query_dimensions(
        self,
        query_vector: tuple[float, ...],
        expected_dimensions: int,
    ) -> None:

        if len(query_vector) != expected_dimensions:
            raise ValueError(
                "Query vector dimensions must match stored embedding dimensions: "
                f"query={len(query_vector)}, embedding={expected_dimensions}"
            )

    def _is_zero_magnitude(self, vector: tuple[float, ...]) -> bool:

        return math.isclose(
            sum(component * component for component in vector),
            0.0,
            abs_tol=0.0,
        )

    def _cosine_similarity(
        self,
        left: tuple[float, ...],
        right: tuple[float, ...],
    ) -> float:

        dot_product = sum(
            left_component * right_component
            for left_component, right_component in zip(left, right)
        )
        left_magnitude = math.sqrt(
            sum(left_component * left_component for left_component in left)
        )
        right_magnitude = math.sqrt(
            sum(right_component * right_component for right_component in right)
        )

        if left_magnitude == 0.0 or right_magnitude == 0.0:
            raise ValueError("Cosine similarity is undefined for zero-magnitude vectors.")

        return dot_product / (left_magnitude * right_magnitude)
