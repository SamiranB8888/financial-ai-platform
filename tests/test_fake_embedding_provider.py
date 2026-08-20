from app.domain.entities.document_chunk import DocumentChunk
from app.infrastructure.embeddings.fake_embedding_provider import (
    FakeEmbeddingProvider,
)


def create_chunk(
    *,
    chunk_id: str = "source-1:1:0",
    source_id: str = "source-1",
    page_number: int = 1,
    chunk_index: int = 0,
    text: str = "sample chunk text",
):

    return DocumentChunk(
        chunk_id=chunk_id,
        source_id=source_id,
        page_number=page_number,
        chunk_index=chunk_index,
        text=text,
        start_offset=0,
        end_offset=len(text),
    )


def test_fake_embedding_provider_returns_deterministic_vectors():

    provider = FakeEmbeddingProvider()
    chunk = create_chunk(text="deterministic text")

    first = provider.embed_chunks([chunk])
    second = provider.embed_chunks([chunk])

    assert first == second


def test_fake_embedding_provider_same_text_produces_same_vector():

    provider = FakeEmbeddingProvider()
    chunk_a = create_chunk(chunk_id="source-1:1:0", text="same text")
    chunk_b = create_chunk(chunk_id="source-1:1:1", text="same text")

    embeddings = provider.embed_chunks([chunk_a, chunk_b])

    assert embeddings[0].vector == embeddings[1].vector


def test_fake_embedding_provider_uses_eight_dimensions():

    provider = FakeEmbeddingProvider()
    embeddings = provider.embed_chunks([create_chunk()])

    assert provider.dimensions == 8
    assert embeddings[0].dimensions == 8
    assert len(embeddings[0].vector) == 8


def test_fake_embedding_provider_preserves_chunk_id():

    provider = FakeEmbeddingProvider()
    chunk = create_chunk(chunk_id="source-abc:2:3")

    embeddings = provider.embed_chunks([chunk])

    assert embeddings[0].chunk_id == "source-abc:2:3"


def test_fake_embedding_provider_preserves_input_order():

    provider = FakeEmbeddingProvider()
    chunks = [
        create_chunk(chunk_id="source-1:1:0", text="first"),
        create_chunk(chunk_id="source-1:1:1", text="second"),
        create_chunk(chunk_id="source-1:1:2", text="third"),
    ]

    embeddings = provider.embed_chunks(chunks)

    assert [embedding.chunk_id for embedding in embeddings] == [
        "source-1:1:0",
        "source-1:1:1",
        "source-1:1:2",
    ]


def test_fake_embedding_provider_returns_empty_list_for_empty_input():

    provider = FakeEmbeddingProvider()

    assert provider.embed_chunks([]) == []


def test_fake_embedding_provider_different_text_produces_different_vector():

    provider = FakeEmbeddingProvider()
    chunks = [
        create_chunk(chunk_id="source-1:1:0", text="alpha text"),
        create_chunk(chunk_id="source-1:1:1", text="beta text"),
    ]

    embeddings = provider.embed_chunks(chunks)

    assert embeddings[0].vector != embeddings[1].vector
