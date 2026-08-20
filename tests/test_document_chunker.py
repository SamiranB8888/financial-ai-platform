from app.domain.entities.document_page import DocumentPage
from app.domain.services.document_chunker import DocumentChunker


def create_page(text: str, source_id: str = "source-1", page_number: int = 1):

    return DocumentPage(
        source_id=source_id,
        page_number=page_number,
        text=text,
    )


def test_chunker_creates_deterministic_chunk_ids():

    chunker = DocumentChunker()
    page = create_page("word " * 120)

    first_run = chunker.chunk_pages([page])
    second_run = chunker.chunk_pages([page])

    assert [chunk.chunk_id for chunk in first_run] == [
        chunk.chunk_id for chunk in second_run
    ]
    assert first_run[0].chunk_id == f"source-1:1:0"


def test_chunker_records_page_local_offsets():

    chunker = DocumentChunker()
    page = create_page("alpha beta gamma delta")

    chunks = chunker.chunk_pages([page], max_chunk_size=12, overlap=0)

    assert chunks[0].start_offset == 0
    assert chunks[0].text == "alpha beta"
    assert chunks[0].end_offset == 10
    assert chunks[1].start_offset == 10
    assert chunks[1].text == " gamma delta"


def test_chunker_applies_overlap_between_chunks():

    chunker = DocumentChunker()
    page = create_page("one two three four five six seven eight")

    chunks = chunker.chunk_pages([page], max_chunk_size=15, overlap=5)

    assert len(chunks) >= 2
    assert chunks[1].start_offset < chunks[0].end_offset
    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1


def test_chunker_prefers_whitespace_boundaries():

    chunker = DocumentChunker()
    page = create_page("alpha beta gamma delta")

    chunks = chunker.chunk_pages(
        [page],
        max_chunk_size=12,
        overlap=0,
    )

    assert chunks[0].text == "alpha beta"
    assert chunks[1].text == " gamma delta"


def test_chunker_resets_chunk_index_per_page():

    chunker = DocumentChunker()
    pages = [
        create_page("alpha beta gamma", page_number=1),
        create_page("delta epsilon zeta", page_number=2),
    ]

    chunks = chunker.chunk_pages(pages, max_chunk_size=10, overlap=0)

    page_one_chunks = [chunk for chunk in chunks if chunk.page_number == 1]
    page_two_chunks = [chunk for chunk in chunks if chunk.page_number == 2]

    assert page_one_chunks[0].chunk_index == 0
    assert page_two_chunks[0].chunk_index == 0
    assert page_one_chunks[0].chunk_id.endswith(":1:0")
    assert any(chunk.chunk_id.endswith(":2:0") for chunk in page_two_chunks)
