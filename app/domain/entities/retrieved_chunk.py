from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: str
    source_id: str
    page_number: int
    text: str
    similarity: float
