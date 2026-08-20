from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentSource:
    source_id: str
    filename: str | None
    content_type: str | None
