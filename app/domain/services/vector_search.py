from abc import ABC, abstractmethod

from app.domain.entities.vector_search_result import VectorSearchResult


class VectorSearch(ABC):

    @abstractmethod
    def search(
        self,
        source_id: str,
        query_vector: tuple[float, ...],
        top_k: int,
    ) -> list[VectorSearchResult]:
        pass
