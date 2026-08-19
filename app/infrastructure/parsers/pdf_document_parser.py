from io import BytesIO

from pypdf import PdfReader

from app.domain.entities.financial_statement import FinancialStatement
from app.infrastructure.parsers.document_parser import DocumentParser
from app.infrastructure.parsers.text_document_parser import TextDocumentParser


class PdfDocumentParser(DocumentParser):

    def __init__(self, text_parser: TextDocumentParser | None = None):
        self.text_parser = text_parser or TextDocumentParser()

    def parse(self, content: bytes) -> FinancialStatement:

        if not content or not content.startswith(b"%PDF"):
            raise ValueError("Document content is not a valid PDF.")

        try:
            reader = PdfReader(BytesIO(content))
        except Exception as exc:
            raise ValueError(
                f"Unable to read PDF document: {exc}"
            ) from exc

        extracted_pages = []

        for page in reader.pages:
            page_text = page.extract_text() or ""
            extracted_pages.append(page_text)

        extracted_text = "\n".join(extracted_pages).strip()

        if not extracted_text:
            raise ValueError("PDF document contains no extractable text.")

        return self.text_parser.parse(extracted_text.encode("utf-8"))
