from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentPage:
    source_id: str
    page_number: int
    text: str
