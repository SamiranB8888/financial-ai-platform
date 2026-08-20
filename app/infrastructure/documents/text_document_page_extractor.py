from app.domain.entities.document_page import DocumentPage
from app.domain.entities.document_source import DocumentSource
from app.domain.services.document_page_extractor import DocumentPageExtractor


class TextDocumentPageExtractor(DocumentPageExtractor):

    def extract(
        self,
        content: bytes,
        source: DocumentSource,
    ) -> list[DocumentPage]:

        if not content or not content.strip():
            raise ValueError("Document content cannot be empty.")

        return [
            DocumentPage(
                source_id=source.source_id,
                page_number=1,
                text=content.decode("utf-8"),
            )
        ]
