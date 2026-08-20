from abc import ABC, abstractmethod

from app.domain.entities.retrieved_chunk import RetrievedChunk


class DocumentRetriever(ABC):

    @abstractmethod
    def retrieve(
        self,
        source_id: str,
        query: str,
        top_k: int,
    ) -> list[RetrievedChunk]:
        pass
