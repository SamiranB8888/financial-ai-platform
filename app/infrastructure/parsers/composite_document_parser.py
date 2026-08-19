from app.domain.entities.financial_statement import FinancialStatement
from app.infrastructure.parsers.document_parser import DocumentParser
from app.infrastructure.parsers.pdf_document_parser import PdfDocumentParser
from app.infrastructure.parsers.text_document_parser import TextDocumentParser


class CompositeDocumentParser(DocumentParser):

    def __init__(
        self,
        text_parser: TextDocumentParser | None = None,
        pdf_parser: PdfDocumentParser | None = None,
    ):
        self.text_parser = text_parser or TextDocumentParser()
        self.pdf_parser = pdf_parser or PdfDocumentParser(
            text_parser=self.text_parser
        )

    def parse(self, content: bytes) -> FinancialStatement:

        if content.startswith(b"%PDF"):
            return self.pdf_parser.parse(content)

        return self.text_parser.parse(content)
