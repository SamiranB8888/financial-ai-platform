import pytest

from app.domain.entities.document_source import DocumentSource
from app.infrastructure.documents.text_document_page_extractor import (
    TextDocumentPageExtractor,
)
from tests.document_test_data import VALID_FINANCIAL_DOCUMENT


def create_source(source_id: str = "txt-source"):

    return DocumentSource(
        source_id=source_id,
        filename="statement.txt",
        content_type="text/plain",
    )


def test_text_page_extractor_returns_single_logical_page():

    extractor = TextDocumentPageExtractor()
    source = create_source()

    pages = extractor.extract(VALID_FINANCIAL_DOCUMENT, source)

    assert len(pages) == 1
    assert pages[0].page_number == 1
    assert pages[0].source_id == source.source_id


def test_text_page_extractor_preserves_original_decoded_text():

    extractor = TextDocumentPageExtractor()
    source = create_source()

    pages = extractor.extract(VALID_FINANCIAL_DOCUMENT, source)

    assert pages[0].text == VALID_FINANCIAL_DOCUMENT.decode("utf-8")


def test_text_page_extractor_rejects_empty_content():

    extractor = TextDocumentPageExtractor()
    source = create_source()

    with pytest.raises(
        ValueError,
        match="Document content cannot be empty.",
    ):
        extractor.extract(b"", source)
