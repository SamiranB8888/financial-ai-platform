from dataclasses import dataclass


@dataclass(frozen=True)
class VectorSearchResult:
    chunk_id: str
    similarity: float
