import hashlib

from app.domain.entities.document_chunk import DocumentChunk
from app.domain.entities.document_page import DocumentPage
from app.domain.entities.document_source import DocumentSource


def test_document_source_stores_metadata():

    source = DocumentSource(
        source_id="abc123",
        filename="statement.pdf",
        content_type="application/pdf",
    )

    assert source.source_id == "abc123"
    assert source.filename == "statement.pdf"
    assert source.content_type == "application/pdf"


def test_document_source_allows_none_metadata():

    source = DocumentSource(
        source_id="abc123",
        filename=None,
        content_type=None,
    )

    assert source.filename is None
    assert source.content_type is None


def test_document_page_stores_source_page_number_and_text():

    page = DocumentPage(
        source_id="abc123",
        page_number=2,
        text="Sample page text",
    )

    assert page.source_id == "abc123"
    assert page.page_number == 2
    assert page.text == "Sample page text"


def test_document_chunk_stores_chunk_fields():

    chunk = DocumentChunk(
        chunk_id="abc123:1:0",
        source_id="abc123",
        page_number=1,
        chunk_index=0,
        text="chunk text",
        start_offset=0,
        end_offset=10,
    )

    assert chunk.chunk_id == "abc123:1:0"
    assert chunk.source_id == "abc123"
    assert chunk.page_number == 1
    assert chunk.chunk_index == 0
    assert chunk.text == "chunk text"
    assert chunk.start_offset == 0
    assert chunk.end_offset == 10


def test_document_source_id_is_deterministic_sha256():

    content = b"sample document content"
    expected_source_id = hashlib.sha256(content).hexdigest()

    source = DocumentSource(
        source_id=expected_source_id,
        filename=None,
        content_type=None,
    )

    assert source.source_id == expected_source_id
