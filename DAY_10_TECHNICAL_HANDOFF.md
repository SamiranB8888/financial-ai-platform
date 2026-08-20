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

**Latest count:** 267 passed (Step 10.8 validation)

## Current Limitations

- No persistence (in-memory only)
- Fake embeddings (`fake-deterministic-v1`, 8 dims)
- No semantic similarity guarantees
- Active source = most recent ingest only
- No `source_id` in agent API
- No citations in API/UI
- `FakeLLMClient` wired by default
- `pytest` / `httpx` not in `requirements.txt`

## Current Git State (Step 10.8)

**HEAD:** `a43768e` — Add document retrieval foundation

**Uncommitted production (Step 10.6):**
- `FinancialAgent` retrieval integration
- `FinancialReasoningContext.retrieved_chunks`
- `FinancialReasoningPromptBuilder` retrieved section
- `DocumentContextRetriever`, `DocumentSourceResolver`
- `list_source_ids()` on chunk repository
- Dependency wiring updates

**Uncommitted tests (Step 10.6–10.7):**
- Agent retrieval tests, source resolver tests, context retriever tests
- E2e validation test files
- `tests/document_pipeline_helpers.py`

**Uncommitted docs (Step 10.8):**
- `README.md`
- `DAY_10_CAPSTONE_COMPLETION.md`
- `DAY_10_TECHNICAL_HANDOFF.md`

**Untracked unrelated:** `Day_9_context.md` (empty placeholder)

## Next Logical Development Opportunities

1. **Commit Steps 10.6–10.8** as separate logical commits
2. **Real embedding provider** implementing `EmbeddingProvider`
3. **Persistent vector store** implementing `ChunkEmbeddingRepository` or new `VectorStore` port
4. **API: optional `source_id`** on agent ask endpoint
5. **Citation response model** — extend schema without breaking existing clients (additive fields)
6. **UI document upload** — wire to `/api/v1/documents/upload`
7. **Production LLM wiring** — config-driven `FakeLLMClient` vs `RealLLMClient`
8. **Add `pytest` to dev dependencies** — `requirements-dev.txt` or optional extras

## Application Startup

```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```

Config: `app/core/config.py` (reads `.env` via pydantic-settings)
