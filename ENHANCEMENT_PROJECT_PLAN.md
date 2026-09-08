# Financial AI Platform — 4-Week Enhancement Project Plan

> A structured 4-week engineering roadmap taking the Financial AI Platform from an in-memory proof-of-concept to a production-grade, explainable, and multi-document financial intelligence system.

---

## 🎯 Executive Overview & Priorities

This enhancement roadmap builds directly on the Clean Architecture foundation (Domain $\rightarrow$ Application $\rightarrow$ Infrastructure) established in Days 1–10. It addresses the three critical architectural upgrades in strict priority order:

1. **Priority 1 (Option A) · The Real AI & Production RAG Engine:** Replace fake deterministic embeddings and hardcoded fake LLMs with real semantic embeddings (OpenAI / FastEmbed) and a persistent vector database (Qdrant / ChromaDB).
2. **Priority 2 (Option B) · Auditability, Citations & Frontend UX:** Expose structured citations and financial evidence in the API response contract, build an interactive citation inspector in the UI, and add an in-browser document upload widget.
3. **Priority 3 (Option C) · Persistent Storage & Multi-Document Intelligence:** Replace volatile in-memory storage with relational database persistence (SQLite / PostgreSQL), enable explicit document targeting (`source_id`), and implement cross-period/peer comparisons.

---

## 🗓️ 4-Week Timeline & Milestone Breakdown

```
Week 1: Option A (Real LLM & Semantic Embeddings)
 ├── Task 1.1: Dynamic LLM Provider Selector (Fake vs Real)
 ├── Task 1.2: Real Embedding Provider (OpenAI / FastEmbed)
 └── Task 1.3: Ingestion Pipeline & Embedding Migration Tests

Week 2: Option A (Persistent Vector DB) + Option B (Citation API)
 ├── Task 2.1: Persistent Vector Store Adapter (ChromaDB / Qdrant)
 ├── Task 2.2: Extended API Response Contract with Citations
 └── Task 2.3: Grounded Agent Citation Formatting & Regression Suite

Week 3: Option B (UI Upload & Interactive Citation Inspector)
 ├── Task 3.1: In-Browser Drag-and-Drop Document Uploader
 ├── Task 3.2: Interactive Citation Footnotes & Source Drawer in UI
 └── Task 3.3: Active Document Status Indicator & Error States

Week 4: Option C (Persistence & Multi-Document Analysis)
 ├── Task 4.1: Relational Persistence Layer (SQLAlchemy + SQLite/Postgres)
 ├── Task 4.2: Explicit Document Targeting (source_id in Agent API)
 ├── Task 4.3: Cross-Period Comparative Analysis Tools
 └── Task 4.4: End-to-End System Validation & Production Documentation
```

---

## 📋 Detailed Week-by-Week Work Breakdown

### **Week 1 · Real LLM Wiring & Semantic Embeddings (Option A - Part 1)**
**Objective:** Transition from mock text hashing to genuine semantic comprehension and live LLM generation.

#### Task 1.1: Dynamic Configuration-Driven LLM Provider Selection
- **Status:** Todo
- **Target File:** `app/dependencies/agent.py`, `app/core/config.py`
- **Description:** Update dependency injection in `app/dependencies/agent.py` so that `get_ask_question_use_case()` reads `settings.llm_provider`.
  - If `llm_provider == "real"`, instantiate the existing `RealLLMClient` (using `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`).
  - If `llm_provider == "fake"` (or unset in test environments), fall back to `FakeLLMClient`.
- **Acceptance Criteria:**
  - Automated tests pass using `FakeLLMClient` with zero network calls.
  - Setting `LLM_PROVIDER=real` in `.env` connects to live OpenAI / compatible API.

#### Task 1.2: Real Embedding Provider Implementation
- **Status:** Todo
- **Target File:** `app/infrastructure/embeddings/openai_embedding_provider.py`
- **Description:** Implement `OpenAIEmbeddingProvider` conforming to the domain port `EmbeddingProvider` (`app/domain/services/embedding_provider.py`).
  - Support batched chunk embeddings.
  - Compute cosine-ready normalized vector arrays.
  - Add optional fallback to local open-source embeddings (e.g., `fastembed` or `sentence-transformers`).
- **Acceptance Criteria:**
  - Semantic similarity holds: synonymous queries (e.g. *"revenue growth"* and *"sales increase"*) achieve high cosine similarity scores (> 0.82).

#### Task 1.3: Document Ingestion Pipeline Adaptation & Unit Testing
- **Status:** Todo
- **Target File:** `app/dependencies/documents.py`, `tests/test_openai_embedding_provider.py`
- **Description:** Wire the real embedding provider into `get_ingest_document_use_case()` while keeping test harnesses isolated using `FakeEmbeddingProvider`.
- **Acceptance Criteria:**
  - Uploaded PDFs and text files are embedded with genuine semantic vectors.
  - Existing 267 tests continue passing without regression.

---

### **Week 2 · Vector Database & Citation API Contract (Option A Part 2 & Option B Part 1)**
**Objective:** Replace in-memory vector storage with a persistent database and make retrieval evidence visible to API clients.

#### Task 2.1: Persistent Vector Database Adapter
- **Status:** Todo
- **Target File:** `app/infrastructure/vector_search/chroma_vector_search.py`
- **Description:** Implement a persistent vector store adapter (using ChromaDB or Qdrant) implementing `VectorSearch` and `ChunkEmbeddingRepository` ports.
  - Persist vector collections and chunk payloads to disk.
  - Implement filtered vector search scoped by `source_id`.
- **Acceptance Criteria:**
  - Vector embeddings and chunk texts persist across application restarts.

#### Task 2.2: Extended API Response Contract with Citations
- **Status:** Todo
- **Target File:** `app/schemas/agent.py`, `app/application/agent/ask_question.py`
- **Description:** Enhance `AskQuestionResponse` schema with backward-compatible additive fields:
  ```json
  {
    "question": "What was the operating profit margin?",
    "answer": "The operating profit margin was 18.5%...",
    "evidence": [
      { "metric": "operating_income", "value": 1850000 },
      { "metric": "revenue", "value": 10000000 }
    ],
    "citations": [
      {
        "chunk_id": "sha256:2:1",
        "page_number": 2,
        "similarity_score": 0.894,
        "excerpt": "Operating income for the period reached $1.85M against revenue of $10.0M..."
      }
    ],
    "tools_applied": ["AnalyzeOperatingMarginTool"]
  }
  ```
- **Acceptance Criteria:**
  - Existing callers expecting `{ "question", "answer" }` continue to function without breaking.
  - Rich responses contain verified chunk IDs and page numbers.

#### Task 2.3: Grounded Agent Citation Attribution & Regression Testing
- **Status:** Todo
- **Target File:** `app/application/agent/financial_agent.py`, `tests/test_agent_citations.py`
- **Description:** Update `FinancialAgent.run()` to collect executed tool evidence and retrieved chunk citations and pass them into the final `AskQuestionResponse` payload.
- **Acceptance Criteria:**
  - 100% of generated responses attribute their claims to either structured tool calculations or retrieved chunk excerpts.

---

### **Week 3 · Web UI Upload & Interactive Citation Inspector (Option B - Part 2)**
**Objective:** Provide a professional, interactive web experience with direct document upload and audit-friendly citation drawers.

#### Task 3.1: In-Browser Document Upload Interface
- **Status:** Todo
- **Target File:** `app/static/index.html`, `app/static/app.js`, `app/static/styles.css`
- **Description:** Add a modern drag-and-drop file upload zone to `index.html`.
  - Wire upload events to `POST /api/v1/documents/upload` via `FormData`.
  - Display upload progress, file size, page count, and extracted financial preview (revenue, assets).
- **Acceptance Criteria:**
  - Users can upload PDF and TXT financial statements directly in the browser without using `curl` or Postman.

#### Task 3.2: Interactive Citation Footnotes & Source Inspector Drawer
- **Status:** Todo
- **Target File:** `app/static/app.js`, `app/static/styles.css`
- **Description:** Render clickable citation badges in chat messages (e.g., `[Page 2, #1]`).
  - Clicking a badge opens a slide-over drawer displaying the full chunk text, source document name, and similarity score.
  - Display structured evidence cards showing raw financial metrics used in calculation tools.
- **Acceptance Criteria:**
  - Stakeholders can visually audit every number generated by the AI against the source document.

#### Task 3.3: Active Document Status Bar & Conversational Ergonomics
- **Status:** Todo
- **Target File:** `app/static/index.html`, `app/static/app.js`
- **Description:** Add an active document header chip showing:
  - Currently active document name and `source_id`.
  - Number of indexed chunks and available financial metrics.
  - Clear / reset button to start a new document session.
- **Acceptance Criteria:**
  - Users always know which document the assistant is querying against.

---

### **Week 4 · Persistence & Multi-Document Intelligence (Option C)**
**Objective:** Support multi-period comparisons, historical trends, and database persistence.

#### Task 4.1: Relational Persistence Layer (SQLAlchemy + SQLite/PostgreSQL)
- **Status:** Todo
- **Target File:** `app/infrastructure/database/`, `app/infrastructure/repositories/sql_financial_data_repository.py`
- **Description:** Implement persistent database repositories for:
  - Document sources, metadata, and timestamps.
  - Parsed `FinancialData` records.
  - Query logs and chat history.
- **Acceptance Criteria:**
  - Financial data and document metadata survive server restarts and process recycling.

#### Task 4.2: Explicit Document Targeting in Agent API
- **Status:** Todo
- **Target File:** `app/schemas/agent.py`, `app/application/documents/document_context_retriever.py`
- **Description:** Add optional `source_id: str | None` to `AskQuestionRequest`.
  - If provided, query targets the specified document.
  - If omitted, fall back to the most recently ingested document.
- **Acceptance Criteria:**
  - Users can query older uploaded documents without re-uploading them.

#### Task 4.3: Cross-Period & Comparative Analysis Tools
- **Status:** Todo
- **Target File:** `app/domain/tools/comparative_financial_analyzer.py`
- **Description:** Introduce multi-document comparative tools:
  - *"Compare Q1 2025 vs Q2 2025 revenue and net margins"*
  - *"Calculate period-over-period variance for operating expenses"*
- **Acceptance Criteria:**
  - Agent successfully identifies multi-document comparison queries, loads both datasets, and computes variance deterministically.

#### Task 4.4: End-to-End Validation, Test Harness & Documentation
- **Status:** Todo
- **Target File:** `tests/test_e2e_enhancements.py`, `README.md`
- **Description:** Build comprehensive end-to-end integration tests covering real embeddings, citations, persistence, and multi-document queries. Update all architecture documentation.
- **Acceptance Criteria:**
  - Complete test suite passes cleanly.
  - Documentation and OpenAPI schemas updated.

---

## 📊 Deliverable Summary Matrix

| Week | Phase | Key Milestone Deliverable | Primary Technology |
| :---: | :--- | :--- | :--- |
| **Week 1** | **Option A (AI)** | Live LLM generation + OpenAI semantic embeddings | OpenAI API, FastEmbed, Pydantic |
| **Week 2** | **Option A + B** | Persistent vector DB (Chroma/Qdrant) + Citation API | ChromaDB / Qdrant, FastAPI |
| **Week 3** | **Option B (UX)** | Browser file uploader + Interactive citation drawer | Vanilla CSS, JavaScript, HTML5 |
| **Week 4** | **Option C (Data)** | Relational DB persistence + Multi-document comparisons | SQLAlchemy, SQLite/Postgres |

---

## 🚀 Getting Started with Week 1 Implementation

When you are ready to begin execution:
1. Set `LLM_PROVIDER=real` and configure `LLM_API_KEY` in `.env`.
2. Implement `OpenAIEmbeddingProvider` in `app/infrastructure/embeddings/`.
3. Update `app/dependencies/agent.py` to instantiate the active provider.
