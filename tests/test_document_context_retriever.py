from app.application.documents.document_context_retriever import (
    DocumentContextRetriever,
)
from app.domain.entities.retrieved_chunk import RetrievedChunk
from app.domain.services.document_retriever import DocumentRetriever
from app.domain.services.document_source_resolver import DocumentSourceResolver


class FakeDocumentRetriever(DocumentRetriever):

    def __init__(self):
        self.retrieve_calls = []

    def retrieve(self, source_id: str, query: str, top_k: int):
        self.retrieve_calls.append(
            {
                "source_id": source_id,
                "query": query,
                "top_k": top_k,
            }
        )
        return [
            RetrievedChunk(
                chunk_id=f"{source_id}:1:0",
                source_id=source_id,
                page_number=1,
                text=query,
                similarity=0.9,
            )
        ]


class FakeDocumentSourceResolver(DocumentSourceResolver):

    def __init__(self, source_id: str | None):
        self.source_id = source_id

    def resolve_active_source_id(self) -> str | None:
        return self.source_id


def test_document_context_retriever_returns_empty_list_without_active_source():

    document_retriever = FakeDocumentRetriever()
    retriever = DocumentContextRetriever(
        document_retriever=document_retriever,
        source_resolver=FakeDocumentSourceResolver(None),
    )

    results = retriever.retrieve_for_question("what are current assets?", top_k=3)

    assert results == []
    assert document_retriever.retrieve_calls == []


def test_document_context_retriever_delegates_to_document_retriever():

    document_retriever = FakeDocumentRetriever()
    retriever = DocumentContextRetriever(
        document_retriever=document_retriever,
        source_resolver=FakeDocumentSourceResolver("source-abc"),
    )

    results = retriever.retrieve_for_question("what are current assets?", top_k=2)

    assert document_retriever.retrieve_calls == [
        {
            "source_id": "source-abc",
            "query": "what are current assets?",
            "top_k": 2,
        }
    ]
    assert results == [
        RetrievedChunk(
            chunk_id="source-abc:1:0",
            source_id="source-abc",
            page_number=1,
            text="what are current assets?",
            similarity=0.9,
        )
    ]


def test_document_context_retriever_passes_question_unchanged():

    document_retriever = FakeDocumentRetriever()
    retriever = DocumentContextRetriever(
        document_retriever=document_retriever,
        source_resolver=FakeDocumentSourceResolver("source-1"),
    )

    retriever.retrieve_for_question("normalized question text", top_k=3)

    assert document_retriever.retrieve_calls[0]["query"] == "normalized question text"


def test_document_context_retriever_passes_top_k():

    document_retriever = FakeDocumentRetriever()
    retriever = DocumentContextRetriever(
        document_retriever=document_retriever,
        source_resolver=FakeDocumentSourceResolver("source-1"),
    )

    retriever.retrieve_for_question("question", top_k=5)

    assert document_retriever.retrieve_calls[0]["top_k"] == 5
