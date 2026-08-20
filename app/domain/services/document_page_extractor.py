from abc import ABC, abstractmethod

from app.domain.entities.document_page import DocumentPage
from app.domain.entities.document_source import DocumentSource


class DocumentPageExtractor(ABC):

    @abstractmethod
    def extract(
        self,
        content: bytes,
        source: DocumentSource,
    ) -> list[DocumentPage]:
        pass
