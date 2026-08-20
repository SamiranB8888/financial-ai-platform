from app.domain.entities.document_chunk import DocumentChunk
from app.domain.entities.retrieved_chunk import RetrievedChunk
from app.domain.exceptions import ChunkNotFoundForRetrievalError
from app.domain.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)
from app.domain.services.document_retriever import DocumentRetriever
from app.domain.services.embedding_provider import EmbeddingProvider
from app.domain.services.vector_search import VectorSearch


class DocumentChunkRetriever(DocumentRetriever):

    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_search: VectorSearch,
        document_chunk_repository: DocumentChunkRepository,
    ):
        self._embedding_provider = embedding_provider
        self._vector_search = vector_search
        self._document_chunk_repository = document_chunk_repository

    def retrieve(
        self,
        source_id: str,
        query: str,
        top_k: int,
    ) -> list[RetrievedChunk]:

        query_chunk = self._build_query_chunk(source_id, query)
        query_embedding = self._embedding_provider.embed_chunks([query_chunk])[0]

        search_results = self._vector_search.search(
            source_id,
            query_embedding.vector,
            top_k,
        )

        if not search_results:
            return []

        chunks_by_id = {
            chunk.chunk_id: chunk
            for chunk in self._document_chunk_repository.get_chunks_by_source(
                source_id
            )
        }

        retrieved_chunks: list[RetrievedChunk] = []

        for search_result in search_results:
            chunk = chunks_by_id.get(search_result.chunk_id)

            if chunk is None:
                raise ChunkNotFoundForRetrievalError(
                    "No document chunk found for vector search result: "
                    f"chunk_id={search_result.chunk_id}, source_id={source_id}"
                )

            retrieved_chunks.append(
                RetrievedChunk(
                    chunk_id=chunk.chunk_id,
                    source_id=chunk.source_id,
                    page_number=chunk.page_number,
                    text=chunk.text,
                    similarity=search_result.similarity,
                )
            )

        return retrieved_chunks

    def _build_query_chunk(
        self,
        source_id: str,
        query: str,
    ) -> DocumentChunk:

        return DocumentChunk(
            chunk_id=f"{source_id}:query:0",
            source_id=source_id,
            page_number=0,
            chunk_index=0,
            text=query,
            start_offset=0,
            end_offset=len(query),
        )
