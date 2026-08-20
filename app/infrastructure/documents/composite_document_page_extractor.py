from app.domain.entities.document_page import DocumentPage
from app.domain.entities.document_source import DocumentSource
from app.domain.services.document_page_extractor import DocumentPageExtractor
from app.infrastructure.documents.pdf_document_page_extractor import (
    PdfDocumentPageExtractor,
)
from app.infrastructure.documents.text_document_page_extractor import (
    TextDocumentPageExtractor,
)


class CompositeDocumentPageExtractor(DocumentPageExtractor):

    def __init__(
        self,
        text_extractor: TextDocumentPageExtractor | None = None,
        pdf_extractor: PdfDocumentPageExtractor | None = None,
    ):
        self.text_extractor = text_extractor or TextDocumentPageExtractor()
        self.pdf_extractor = pdf_extractor or PdfDocumentPageExtractor()

    def extract(
        self,
        content: bytes,
        source: DocumentSource,
    ) -> list[DocumentPage]:

        if content.startswith(b"%PDF"):
            return self.pdf_extractor.extract(content, source)

        return self.text_extractor.extract(content, source)
