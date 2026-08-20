from io import BytesIO

from pypdf import PdfReader

from app.domain.entities.document_page import DocumentPage
from app.domain.entities.document_source import DocumentSource
from app.domain.services.document_page_extractor import DocumentPageExtractor


class PdfDocumentPageExtractor(DocumentPageExtractor):

    def extract(
        self,
        content: bytes,
        source: DocumentSource,
    ) -> list[DocumentPage]:

        if not content or not content.startswith(b"%PDF"):
            raise ValueError("Document content is not a valid PDF.")

        try:
            reader = PdfReader(BytesIO(content))
        except Exception as exc:
            raise ValueError(
                f"Unable to read PDF document: {exc}"
            ) from exc

        pages: list[DocumentPage] = []

        for page_number, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""
            pages.append(
                DocumentPage(
                    source_id=source.source_id,
                    page_number=page_number,
                    text=page_text,
                )
            )

        if not pages:
            raise ValueError("PDF document contains no pages.")

        if not any(page.text.strip() for page in pages):
            raise ValueError("PDF document contains no extractable text.")

        return pages
