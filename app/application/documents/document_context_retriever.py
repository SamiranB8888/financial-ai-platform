from app.domain.entities.retrieved_chunk import RetrievedChunk
from app.domain.services.document_retriever import DocumentRetriever
from app.domain.services.document_source_resolver import DocumentSourceResolver


class DocumentContextRetriever:

    def __init__(
        self,
        document_retriever: DocumentRetriever,
        source_resolver: DocumentSourceResolver,
    ):
        self._document_retriever = document_retriever
        self._source_resolver = source_resolver

    def retrieve_for_question(
        self,
        question: str,
        top_k: int = 3,
    ) -> list[RetrievedChunk]:

        source_id = self._source_resolver.resolve_active_source_id()

        if source_id is None:
            return []

        return self._document_retriever.retrieve(
            source_id,
            question,
            top_k,
        )
