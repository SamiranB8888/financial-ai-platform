from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    source_id: str
    page_number: int
    chunk_index: int
    text: str
    start_offset: int
    end_offset: int
