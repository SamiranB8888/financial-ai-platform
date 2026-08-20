# Financial AI Platform

A conversational financial analysis platform built with Python and FastAPI. It combines structured financial statement parsing, deterministic financial analysis tools, grounded evidence generation, document chunking, in-memory vector retrieval, and LLM-based reasoning behind a simple web chat UI.

The capstone implementation is intentionally lightweight: in-memory repositories, a deterministic fake embedding provider, and no external vector database.

## 1. Project Overview

The application lets users:

1. Upload financial documents (text or PDF)
2. Extract structured `FinancialData` from those documents
3. Ask financial questions through a web UI or API
4. Receive answers grounded in deterministic calculations, structured evidence, and retrieved document excerpts

The platform combines two parallel pipelines:

- **Financial analysis** — parse statements, run analysis tools, build evidence
- **Document retrieval** — chunk documents, embed chunks, search vectors, retrieve relevant excerpts

`FinancialAgent` merges both paths into a single grounded reasoning prompt sent to an LLM.

## 2. Architecture

The project follows Clean Architecture with manual dependency injection:

```
┌─────────────────────────────────────────────────────────────┐
│  API (FastAPI)          UI (static HTML/CSS/JS)             │
├─────────────────────────────────────────────────────────────┤
│  Application (use cases, agent, prompt builder, retrieval)  │
├─────────────────────────────────────────────────────────────┤
│  Domain (entities, services, repository interfaces)         │
├─────────────────────────────────────────────────────────────┤
│  Infrastructure (parsers, LLM, in-memory repos, embeddings) │
└─────────────────────────────────────────────────────────────┘
```

**Domain** — business entities and contracts (`FinancialData`, `DocumentChunk`, `EmbeddingProvider`, `VectorSearch`, `DocumentRetriever`)

**Application** — orchestration (`IngestDocumentUseCase`, `FinancialAgent`, `DocumentContextRetriever`, `FinancialReasoningPromptBuilder`)

**Infrastructure** — concrete implementations (parsers, `FakeEmbeddingProvider`, `InMemoryVectorSearch`, in-memory repositories)

**API** — HTTP endpoints under `/api/v1`

**UI** — static files served from `app/static/`

## 3. End-to-End Flow

### A. Financial analysis flow

```
Upload → DocumentParser → FinancialStatement → FinancialData
                                              ↓
User question → FinancialAgent → tool selection → analysis tools
                                              ↓
                              FinancialEvidenceBuilder → evidence
```

### B. Document retrieval flow

```
Upload → PageExtractor → DocumentPage → DocumentChunker → DocumentChunk
                                                        ↓
                                              EmbeddingProvider → ChunkEmbedding
                                                        ↓
User question → DocumentContextRetriever → VectorSearch → RetrievedChunk
```

### C. Combined agent flow

```
FinancialAgent.run(question)
  → normalize question
  → select tools
  → load FinancialData
  → build evidence
  → execute tools
  → retrieve document chunks (if a document was ingested)
  → build FinancialReasoningContext
  → build grounded prompt
  → LLM → answer
```

When no document has been ingested, retrieval returns an empty list and the prompt omits the retrieved-document section.

## 4. Project Structure

```
app/
  api/v1/endpoints/     # FastAPI route handlers
  application/          # Use cases and orchestration
    agent/              # FinancialAgent, tools, prompt builder
    documents/          # Ingest and retrieval orchestration
  core/                 # Settings
  dependencies/         # Manual DI wiring
  domain/
    entities/           # Dataclasses / value objects
    repositories/       # Repository ABCs
    services/           # Domain service ABCs
  infrastructure/       # Parsers, LLM, embeddings, vector search, repos
  schemas/              # API request/response models
  static/               # Chat UI assets
tests/                  # Pytest suite
```

| Layer | Responsibility |
|-------|----------------|
| `app/domain` | Pure business logic, no vendor SDKs |
| `app/application` | Coordinate domain ports into use cases |
| `app/infrastructure` | External I/O and in-memory persistence |
| `app/api` | HTTP boundary |
| `app/dependencies` | Compose implementations for runtime |
| `tests` | Unit, integration, API, UI, and e2e validation |

## 5. Financial Reasoning

| Component | Role |
|-----------|------|
| `FinancialData` | Structured numeric fields from parsed statements |
| `FinancialEvidence` | Metric/value/source tuples from `FinancialData` |
| `FinancialEvidenceBuilder` | Deterministically maps `FinancialData` fields to evidence |
| `FinancialReasoningContext` | Question, data, tool results, evidence, retrieved chunks |
| `FinancialReasoningPromptBuilder` | Formats the LLM prompt |
| `FinancialAgent` | Orchestrates tools, evidence, retrieval, and LLM call |

**Evidence vs retrieved excerpts:** `FinancialEvidence` represents structured financial facts derived from parsed statement data (`source: "financial_data"`). `RetrievedChunk` represents text excerpts from uploaded documents with chunk metadata and similarity scores. They are kept in separate prompt sections so financial numbers remain grounded in deterministic analysis while document text provides supplementary context.

## 6. Document Pipeline

| Entity | Description |
|--------|-------------|
| `DocumentSource` | `source_id`, optional `filename`, optional `content_type` |
| `DocumentPage` | One page of text with `page_number` (1-based) |
| `DocumentChunk` | Text segment with offsets and provenance |

**`source_id`** — SHA-256 hash of raw document bytes (computed in `IngestDocumentUseCase`)

**Chunk ID format** — `{source_id}:{page_number}:{chunk_index}`

**Chunking defaults** (`DocumentChunker`):
- Maximum chunk size: **500 characters**
- Overlap: **50 characters**
- Breaks on whitespace boundaries when possible
- Offsets are page-local

**Repositories:** `DocumentChunkRepository` stores chunks keyed by `source_id`

## 7. Embeddings

| Component | Role |
|-----------|------|
| `EmbeddingProvider` | Domain port for batch chunk embedding |
| `FakeEmbeddingProvider` | Deterministic SHA-256-based vectors for testing |
| `ChunkEmbedding` | `chunk_id`, `vector`, `dimensions`, `model_name` |
| `ChunkEmbeddingRepository` | Persists embeddings by source |

The capstone uses **`FakeEmbeddingProvider`** only:
- `model_name = "fake-deterministic-v1"`
- `dimensions = 8`
- Same text always produces the same vector
- **Not** a production semantic embedding model

## 8. Vector Search

| Component | Role |
|-----------|------|
| `VectorSearch` | Domain port for similarity search |
| `InMemoryVectorSearch` | Cosine similarity over in-memory embeddings |
| `VectorSearchResult` | `chunk_id` + `similarity` score |

Behavior:
- Cosine similarity ranking (descending)
- Tie-breaking by `chunk_id` ascending
- `top_k` limiting
- Validates empty query vectors, zero-magnitude vectors, dimension mismatches, and invalid `top_k`

This is an **in-memory** implementation, not a production vector database.

## 9. Retrieval

| Component | Role |
|-----------|------|
| `DocumentRetriever` | Domain port: `retrieve(source_id, query, top_k)` |
| `DocumentChunkRetriever` | Embeds query, vector-searches, resolves chunks |
| `DocumentContextRetriever` | Application facade for agent use |
| `DocumentSourceResolver` | Resolves the active document source |

**Active source rule:** `InMemoryDocumentSourceResolver` returns the **most recently ingested** `source_id` from `DocumentChunkRepository.list_source_ids()`, or `None` if no documents exist.

Raises `ChunkNotFoundForRetrievalError` when vector search returns a `chunk_id` with no matching stored chunk.

## 10. Grounded Reasoning

Final prompt structure (when retrieval is active):

```
User question
Analysis section(s)          # single- or multi-tool
Evidence / Source Facts
Retrieved Document Excerpts  # omitted when empty
Instructions
```

Grounding rules include:
- Use only provided financial facts, analysis results, and evidence
- Do not invent or estimate financial values
- Do not introduce unsupported claims
- Use retrieved excerpts as **supplementary** context
- Financial numbers must still come from deterministic analysis and evidence

## 11. API

### `GET /`

Serves the chat UI (`app/static/index.html`).

### `GET /api/v1/health`

**Response:**
```json
{
  "status": "healthy",
  "service": "Financial AI Platform",
  "version": "0.1.0"
}
```

### `POST /api/v1/agent/ask`

**Request:**
```json
{
  "question": "What is the current ratio?"
}
```

**Response:**
```json
{
  "question": "What is the current ratio?",
  "answer": "..."
}
```

The response does **not** include retrieved chunks or citations.

### `POST /api/v1/documents/upload`

Multipart file upload (`file` field).

**Response:**
```json
{
  "message": "Document uploaded successfully",
  "current_assets": 120000.0,
  "current_liabilities": 30000.0,
  "net_assets_beginning": 100000.0,
  "net_assets_end": 190000.0,
  "change_in_net_assets": 90000.0,
  "extraordinary_loss": -5000.0
}
```

## 12. UI

Static chat interface in `app/static/`:

- `index.html` — layout and form
- `app.js` — calls `POST /api/v1/agent/ask`, manages message list and loading state
- `styles.css` — presentation

Features:
- Minimum question length validation (3 characters)
- User and assistant message bubbles
- Conversation history in the page
- Loading indicator while waiting for the API
- Error handling for failed requests

The UI does not upload documents; document ingestion is via the API.

## 13. Setup

### Prerequisites

- Python 3.11+ recommended
- `pip`

### Install

```bash
cd financial-ai-platform
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

`requirements-dev.txt` includes runtime dependencies plus `pytest` and `httpx` for the test suite. For application runtime only, use `pip install -r requirements.txt`.

Optional environment file:

```bash
cp .env.example .env
```

### Run tests

```bash
.venv/bin/python -m pytest --ignore=tests/test_real_llm_client.py
```

### Start the application

```bash
.venv/bin/uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/` for the chat UI.

## 14. Testing

Run the full suite:

```bash
pytest --ignore=tests/test_real_llm_client.py
```

`tests/test_real_llm_client.py` is excluded by default because it requires a configured real LLM API.

The suite covers:

- Domain entities and services
- Financial analysis and evidence
- Document ingestion, chunking, and page extraction
- Embeddings and embedding repository
- Vector search
- Document retrieval and context retrieval
- FinancialAgent integration and prompt grounding
- API endpoints
- Chat UI static assets
- End-to-end ingestion → retrieval → agent validation

Use `pytest -q` for quiet output. Project config: `pytest.ini` sets `pythonpath = .`.

## 15. Known Limitations

| Area | Current state |
|------|----------------|
| Embeddings | `FakeEmbeddingProvider` only (deterministic, not semantic) |
| Vector search | In-memory cosine similarity, not a vector DB |
| Persistence | All repositories are in-memory; data is lost on restart |
| Active source | Most recently ingested document only; no client `source_id` selection |
| Multi-document | No per-question document picker |
| API citations | `retrieved_chunks` not exposed in API responses |
| UI citations | No chunk/source display in the chat UI |
| LLM default | `FakeLLMClient` in DI wiring for capstone demos |
| Real LLM | `RealLLMClient` exists but is not wired by default |

## 16. Future Evolution

Logical next steps (not implemented):

- Real embedding provider (e.g. OpenAI, Azure)
- Persistent vector database (pgvector, Chroma, FAISS, Pinecone)
- Explicit `source_id` in API requests
- Multi-document retrieval and ranking
- Structured citations in API responses
- Citation-aware UI
- Production observability and logging
- Persistent financial and document storage
