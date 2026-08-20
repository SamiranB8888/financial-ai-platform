import hashlib

from app.application.documents.document_context_retriever import (
    DocumentContextRetriever,
)
from app.domain.entities.retrieved_chunk import RetrievedChunk
from tests.document_test_data import VALID_FINANCIAL_DOCUMENT
from tests.test_financial_agent import (
    CapturingPromptBuilder,
    CountingFinancialDataRepository,
    FakeLLMClient,
    assert_evidence_section_has_no_fake_provenance,
    assert_prompt_contains_expected_evidence_lines,
    create_financial_agent,
    create_financial_data,
    extract_evidence_section,
)


class RecordingDocumentContextRetriever(DocumentContextRetriever):

    def __init__(self, retrieved_chunks: list[RetrievedChunk]):
        self.retrieved_chunks = retrieved_chunks
        self.retrieve_calls = []

    def retrieve_for_question(self, question: str, top_k: int = 3):
        self.retrieve_calls.append(
            {
                "question": question,
                "top_k": top_k,
            }
        )
        return list(self.retrieved_chunks)


def create_retrieved_chunk(
    *,
    chunk_id: str = "source-1:1:0",
    source_id: str = "source-1",
    page_number: int = 1,
    text: str = "current_assets: 120000",
    similarity: float = 0.95,
):

    return RetrievedChunk(
        chunk_id=chunk_id,
        source_id=source_id,
        page_number=page_number,
        text=text,
        similarity=similarity,
    )


def test_financial_agent_passes_retrieved_chunks_into_reasoning_context():

    prompt_builder = CapturingPromptBuilder()
    document_context_retriever = RecordingDocumentContextRetriever(
        [
            create_retrieved_chunk(),
        ]
    )
    agent = create_financial_agent(
        FakeLLMClient(),
        CountingFinancialDataRepository(create_financial_data()),
        prompt_builder=prompt_builder,
        document_context_retriever=document_context_retriever,
    )

    agent.run("What is the current ratio?")

    assert prompt_builder.last_context.retrieved_chunks == [
        create_retrieved_chunk()
    ]


def test_financial_agent_passes_normalized_question_to_retriever():

    document_context_retriever = RecordingDocumentContextRetriever([])
    agent = create_financial_agent(
        FakeLLMClient(),
        CountingFinancialDataRepository(create_financial_data()),
        document_context_retriever=document_context_retriever,
    )

    agent.run("  What is the current ratio?  ")

    assert document_context_retriever.retrieve_calls == [
        {
            "question": "what is the current ratio?",
            "top_k": 3,
        }
    ]


def test_financial_agent_passes_retrieval_top_k():

    document_context_retriever = RecordingDocumentContextRetriever([])
    agent = create_financial_agent(
        FakeLLMClient(),
        CountingFinancialDataRepository(create_financial_data()),
        document_context_retriever=document_context_retriever,
        retrieval_top_k=5,
    )

    agent.run("What is the current ratio?")

    assert document_context_retriever.retrieve_calls[0]["top_k"] == 5


def test_financial_agent_omits_retrieved_document_section_when_empty():

    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(create_financial_data()),
        document_context_retriever=RecordingDocumentContextRetriever([]),
    )

    agent.run("What is the current ratio?")

    assert "Retrieved Document Excerpts:" not in llm_client.last_prompt


def test_financial_agent_includes_retrieved_document_section_when_present():

    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(create_financial_data()),
        document_context_retriever=RecordingDocumentContextRetriever(
            [
                create_retrieved_chunk(
                    chunk_id="source-abc:2:1",
                    page_number=2,
                    text="current_assets: 120000",
                    similarity=0.91,
                )
            ]
        ),
    )

    agent.run("What is the current ratio?")

    assert "Retrieved Document Excerpts:" in llm_client.last_prompt
    assert (
        "- chunk_id: source-abc:2:1 | page: 2 | similarity: 0.91"
        in llm_client.last_prompt
    )
    assert "  current_assets: 120000" in llm_client.last_prompt


def test_financial_agent_preserves_existing_evidence_section():

    llm_client = FakeLLMClient()
    financial_data = create_financial_data()
    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(financial_data),
        document_context_retriever=RecordingDocumentContextRetriever(
            [create_retrieved_chunk()]
        ),
    )

    agent.run("What is the current ratio?")

    assert_prompt_contains_expected_evidence_lines(
        llm_client.last_prompt,
        financial_data,
    )
    assert_evidence_section_has_no_fake_provenance(llm_client.last_prompt)


def test_financial_agent_preserves_existing_financial_analysis_results():

    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(create_financial_data()),
        document_context_retriever=RecordingDocumentContextRetriever(
            [create_retrieved_chunk()]
        ),
    )

    agent.run("What is the current ratio?")

    assert "Identified financial metric: current_ratio" in llm_client.last_prompt
    assert "Current ratio: 33.26" in llm_client.last_prompt


def test_retrieved_document_section_appears_after_evidence_and_before_instructions():

    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        CountingFinancialDataRepository(create_financial_data()),
        document_context_retriever=RecordingDocumentContextRetriever(
            [create_retrieved_chunk()]
        ),
    )

    agent.run("What is the current ratio?")

    prompt = llm_client.last_prompt
    evidence_section = extract_evidence_section(prompt)

    assert "Retrieved Document Excerpts:" not in evidence_section
    assert prompt.index("Evidence / Source Facts:") < prompt.index(
        "Retrieved Document Excerpts:"
    )
    assert prompt.index("Retrieved Document Excerpts:") < prompt.index(
        "Instructions:"
    )


def test_ingest_then_ask_includes_retrieved_document_text_in_prompt():

    from app.application.documents.document_chunk_retriever import (
        DocumentChunkRetriever,
    )
    from app.application.documents.document_context_retriever import (
        DocumentContextRetriever,
    )
    from app.application.documents.ingest_document import IngestDocumentUseCase
    from app.domain.services.document_chunker import DocumentChunker
    from app.domain.services.financial_statement_mapper import (
        FinancialStatementMapper,
    )
    from app.infrastructure.documents.composite_document_page_extractor import (
        CompositeDocumentPageExtractor,
    )
    from app.infrastructure.documents.in_memory_document_source_resolver import (
        InMemoryDocumentSourceResolver,
    )
    from app.infrastructure.embeddings.fake_embedding_provider import (
        FakeEmbeddingProvider,
    )
    from app.infrastructure.parsers.composite_document_parser import (
        CompositeDocumentParser,
    )
    from app.infrastructure.repositories.financial_data_repository import (
        InMemoryFinancialDataRepository,
    )
    from app.infrastructure.repositories.in_memory_chunk_embedding_repository import (
        InMemoryChunkEmbeddingRepository,
    )
    from app.infrastructure.repositories.in_memory_document_chunk_repository import (
        InMemoryDocumentChunkRepository,
    )
    from app.infrastructure.vector_search.in_memory_vector_search import (
        InMemoryVectorSearch,
    )

    financial_data_repository = InMemoryFinancialDataRepository()
    document_chunk_repository = InMemoryDocumentChunkRepository()
    chunk_embedding_repository = InMemoryChunkEmbeddingRepository()
    embedding_provider = FakeEmbeddingProvider()

    ingest_use_case = IngestDocumentUseCase(
        parser=CompositeDocumentParser(),
        mapper=FinancialStatementMapper(),
        financial_data_repository=financial_data_repository,
        page_extractor=CompositeDocumentPageExtractor(),
        chunker=DocumentChunker(),
        chunk_repository=document_chunk_repository,
        embedding_provider=embedding_provider,
        chunk_embedding_repository=chunk_embedding_repository,
    )
    document_context_retriever = DocumentContextRetriever(
        document_retriever=DocumentChunkRetriever(
            embedding_provider=embedding_provider,
            vector_search=InMemoryVectorSearch(chunk_embedding_repository),
            document_chunk_repository=document_chunk_repository,
        ),
        source_resolver=InMemoryDocumentSourceResolver(
            document_chunk_repository
        ),
    )

    source_id = hashlib.sha256(VALID_FINANCIAL_DOCUMENT).hexdigest()

    ingest_use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        financial_data_repository,
        prompt_builder=CapturingPromptBuilder(),
        document_context_retriever=document_context_retriever,
    )

    agent.run("What is the current ratio?")

    prompt = llm_client.last_prompt

    assert "Retrieved Document Excerpts:" in prompt
    assert "current_assets: 120000" in prompt
    assert f"- chunk_id: {source_id}:1:0" in prompt
    assert "Identified financial metric: current_ratio" in prompt
    assert "Current ratio:" in prompt
