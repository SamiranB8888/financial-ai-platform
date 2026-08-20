# Day 10 — Technical Handoff

Quick-reference for continuing development on the Financial AI Platform.

## Current Architecture

```
FastAPI (app/main.py)
  ├── /api/v1/health
  ├── /api/v1/agent/ask
  ├── /api/v1/documents/upload
  └── /  (static chat UI)

app/dependencies/
  ├── agent.py      → FinancialAgent, shared financial_data_repository
  └── documents.py  → ingest stack, retrieval stack, shared document repos
```

**Layers:** Domain → Application → Infrastructure. API and UI sit above Application.

## Important Classes

### Domain entities
| Class | File |
|-------|------|
| `FinancialData` | `app/domain/entities/financial_data.py` |
| `FinancialEvidence` | `app/domain/entities/financial_evidence.py` |
| `FinancialReasoningContext` | `app/domain/entities/financial_reasoning_context.py` |
| `DocumentSource` | `app/domain/entities/document_source.py` |
| `DocumentPage` | `app/domain/entities/document_page.py` |
| `DocumentChunk` | `app/domain/entities/document_chunk.py` |
| `ChunkEmbedding` | `app/domain/entities/chunk_embedding.py` |
| `VectorSearchResult` | `app/domain/entities/vector_search_result.py` |
| `RetrievedChunk` | `app/domain/entities/retrieved_chunk.py` |

### Domain ports (ABCs)
| Port | File |
|------|------|
| `DocumentChunkRepository` | `app/domain/repositories/document_chunk_repository.py` |
| `ChunkEmbeddingRepository` | `app/domain/repositories/chunk_embedding_repository.py` |
| `EmbeddingProvider` | `app/domain/services/embedding_provider.py` |
| `VectorSearch` | `app/domain/services/vector_search.py` |
| `DocumentRetriever` | `app/domain/services/document_retriever.py` |
| `DocumentSourceResolver` | `app/domain/services/document_source_resolver.py` |
| `DocumentPageExtractor` | `app/domain/services/document_page_extractor.py` |

### Application orchestration
| Class | File |
|-------|------|
| `IngestDocumentUseCase` | `app/application/documents/ingest_document.py` |
| `DocumentChunkRetriever` | `app/application/documents/document_chunk_retriever.py` |
| `DocumentContextRetriever` | `app/application/documents/document_context_retriever.py` |
| `FinancialAgent` | `app/application/agent/financial_agent.py` |
| `FinancialReasoningPromptBuilder` | `app/application/agent/financial_reasoning_prompt_builder.py` |
| `AskQuestionUseCase` | `app/application/agent/ask_question.py` |

### Infrastructure implementations
| Class | File |
|-------|------|
| `FakeEmbeddingProvider` | `app/infrastructure/embeddings/fake_embedding_provider.py` |
| `InMemoryVectorSearch` | `app/infrastructure/vector_search/in_memory_vector_search.py` |
| `InMemoryDocumentChunkRepository` | `app/infrastructure/repositories/in_memory_document_chunk_repository.py` |
| `InMemoryChunkEmbeddingRepository` | `app/infrastructure/repositories/in_memory_chunk_embedding_repository.py` |
| `InMemoryDocumentSourceResolver` | `app/infrastructure/documents/in_memory_document_source_resolver.py` |
| `FakeLLMClient` | `app/infrastructure/llm/fake_llm_client.py` |

## Dependency Wiring

### `app/dependencies/documents.py`
```python
document_chunk_repository          # InMemoryDocumentChunkRepository
chunk_embedding_repository         # InMemoryChunkEmbeddingRepository
embedding_provider                 # FakeEmbeddingProvider
document_chunk_retriever           # DocumentChunkRetriever
document_source_resolver           # InMemoryDocumentSourceResolver
document_context_retriever         # DocumentContextRetriever
get_ingest_document_use_case()     # wires ingest + shared financial_data_repository
```

### `app/dependencies/agent.py`
```python
financial_data_repository          # InMemoryFinancialDataRepository (shared with ingest)
get_ask_question_use_case()        # lazy-imports document_context_retriever
                                   # wires FinancialAgent with retrieval_top_k=3
```

**Circular import note:** `documents.py` imports `financial_data_repository` from `agent.py`. `agent.py` lazy-imports `document_context_retriever` inside `get_ask_question_use_case()`.

## API Contracts

### `POST /api/v1/agent/ask`
```json
// Request
{ "question": "What is the current ratio?" }

// Response
{ "question": "...", "answer": "..." }
```
Schema: `app/schemas/agent.py`

### `POST /api/v1/documents/upload`
Multipart `file` → `DocumentUploadResponse` with parsed financial fields.
Schema: `app/schemas/documents.py`

## Retrieval Flow

```
FinancialAgent.run(question)
  → DocumentContextRetriever.retrieve_for_question(question, top_k=3)
      → DocumentSourceResolver.resolve_active_source_id()
          → last entry in DocumentChunkRepository.list_source_ids()
      → DocumentChunkRetriever.retrieve(source_id, question, top_k)
          → EmbeddingProvider.embed_chunks([synthetic query chunk])
          → VectorSearch.search(source_id, query_vector, top_k)
          → DocumentChunkRepository.get_chunks_by_source() for lookup
      → list[RetrievedChunk]
```

**Chunk ID format:** `{source_id}:{page_number}:{chunk_index}`

**Source ID:** `sha256(document_bytes).hexdigest()`

## Prompt Structure

```
User question: ...

[Single tool]
  Identified financial metric: ...
  Source financial data: ...
  Deterministic calculation result: ...
  Structured result: ...

[Multi tool]
  Analysis 1: ...
  Analysis 2: ...

Evidence / Source Facts:
  - metric = value (source: financial_data)

Retrieved Document Excerpts:        # omitted when empty
  - chunk_id: ... | page: ... | similarity: ...
    {text}

Instructions:
  - grounding rules
  - supplementary document context rules
```

## Test Commands

```bash
# Full suite
pytest --ignore=tests/test_real_llm_client.py

# Isolated e2e helpers
tests/document_pipeline_helpers.py  → create_isolated_document_pipeline()

# Key e2e test files
tests/test_e2e_document_ingestion_validation.py
tests/test_e2e_retrieval_validation.py
tests/test_e2e_agent_grounded_reasoning_validation.py
tests/test_e2e_api_regression.py
```

**Latest count:** 267 passed (Step 10.9 validation)

## Current Limitations

- No persistence (in-memory only)
- Fake embeddings (`fake-deterministic-v1`, 8 dims)
- No semantic similarity guarantees
- Active source = most recent ingest only
- No `source_id` in agent API
- No citations in API/UI
- `FakeLLMClient` wired by default
- Dev test dependencies in `requirements-dev.txt`

## Current Git State (Step 10.9)

**HEAD:** `081dcb5` — Integrate document retrieval and complete Day 10

**Working tree:** clean except untracked `Day_9_context.md`

**Included in `081dcb5`:**
- FinancialAgent retrieval integration (Step 10.6)
- End-to-end validation tests (Step 10.7)
- README and handoff documentation (Step 10.8)

## Next Logical Development Opportunities

1. **Real embedding provider** implementing `EmbeddingProvider`
2. **Persistent vector store** implementing `ChunkEmbeddingRepository` or new `VectorStore` port
3. **API: optional `source_id`** on agent ask endpoint
4. **Citation response model** — extend schema without breaking existing clients (additive fields)
5. **UI document upload** — wire to `/api/v1/documents/upload`
6. **Production LLM wiring** — config-driven `FakeLLMClient` vs `RealLLMClient`

## Application Startup

```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```

Config: `app/core/config.py` (reads `.env` via pydantic-settings)
