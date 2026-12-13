# TechNova HR Assistant — Location-Aware HR RAG Chatbot

A policy-grounded HR assistant for TechNova Solutions Pvt. Ltd. It answers employee questions using internal HR policy PDFs and retrieves both common company policies and applicable state-specific addenda based on the employee's work location.

## Phase 1 status

**Core Phase 1 implementation is complete and locally tested.** The application includes PDF ingestion, metadata-based Chroma retrieval, LLM-based query understanding, LangGraph orchestration, source references, and a Streamlit chat interface.

The test results below are from the developer's local run. The repository files are being synchronized with that working implementation; this README does not claim that a hosted deployment or automated CI test has been completed.

## Features

- PDF ingestion with page-level metadata.
- Chunking and embeddings using Hugging Face `BAAI/bge-small-en-v1.5`.
- Persistent ChromaDB vector store.
- Query understanding using Groq `llama-3.3-70b-versatile`.
- Classification into six HR categories: leave, expense, attendance/WFH, compensation, exit, and handbook.
- City-to-state interpretation for supported Indian locations.
- Retrieval of common policy plus the applicable location addendum.
- LangGraph workflow for clarification, retrieval, and grounded answer generation.
- PDF filename and page references displayed with answers.
- Streamlit chat UI with work-location input and session-based display history.
- Safe handling of unsupported questions and employee-specific records not present in policy PDFs.

## Tech stack

| Area | Technology |
|---|---|
| Language | Python 3.11+ |
| Environment / package management | uv |
| LLM | Groq — llama-3.3-70b-versatile |
| Embeddings | Hugging Face — BAAI/bge-small-en-v1.5 |
| Orchestration | LangGraph |
| RAG / document processing | LangChain, PyPDFLoader, RecursiveCharacterTextSplitter |
| Vector database | ChromaDB |
| UI | Streamlit |
| Configuration | python-dotenv |

## Architecture

```text
HR policy PDFs
    |
    v
PDF loading (page-level documents)
    |
    v
Metadata extraction
(filename, category, scope, state, version, page)
    |
    v
Text chunking
    |
    v
Hugging Face embeddings
    |
    v
ChromaDB
    |
    v
Employee question + work location
    |
    v
Groq query understanding
(location, state, category, intent, clarification)
    |
    v
LangGraph workflow
    |-- Ask for clarification when location is missing/ambiguous
    |-- Retrieve common policy chunks
    |-- Retrieve applicable state addendum chunks
    |-- Generate answer using retrieved policy context only
    |
    v
Answer + unique PDF/page source references
    |
    v
Streamlit chat interface
```

## Repository structure

```text
hr-rag-chatbot/
├── app.py
├── config.py
├── pyproject.toml
├── requirements.txt
├── README.md
├── session.md
├── .env                    # local only; never commit
├── data/
│   ├── raw/                # HR policy PDFs
│   └── chroma_db/          # generated local vector database
└── src/
    ├── __init__.py
    ├── ingest_pdfs.py
    ├── metadata_map.py
    ├── ingest.py
    ├── vectorstore.py
    ├── query_understanding.py
    ├── graph.py
    ├── test_search.py
    ├── test_query_understanding.py
    └── test_graph.py
```

## Policy dataset

The fictional TechNova test dataset contains common HR policies and location-specific addenda. The location coverage used in this project includes Delhi, Haryana, Uttar Pradesh, Karnataka, Maharashtra, Telangana, Rajasthan, Madhya Pradesh, Tamil Nadu, Odisha, and West Bengal.

The dataset's policy values are fictional examples for testing retrieval and grounding. They are not legal advice and should not be treated as verified statutory entitlements.

Place the PDF files under `data/raw/` before building the vector store. The generated Chroma database is local and is not required to be committed.

## Setup — Windows PowerShell

### 1. Clone the repository

```powershell
git clone https://github.com/SarvagyJain/hr-rag-chatbot.git
cd hr-rag-chatbot
```

### 2. Install uv (if needed) and dependencies

If uv is already installed:

```powershell
uv sync
```

Alternatively, install from requirements:

```powershell
uv pip install -r requirements.txt
```

### 3. Create the environment file

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit `.env` or share your API key.

### 4. Add policy PDFs

Place the HR policy PDFs inside:

```text
data/raw/
```

### 5. Build the vector database

```powershell
uv run python -m src.ingest
```

This rebuilds the configured Chroma collection from the PDFs in `data/raw/`.

### 6. Run query-understanding tests

```powershell
uv run python -m src.test_query_understanding
```

### 7. Run end-to-end LangGraph tests

```powershell
uv run python -m src.test_graph
```

### 8. Launch Streamlit

```powershell
uv run streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Tested Phase 1 scenarios

The developer ran the following end-to-end scenarios locally:

| Scenario | Observed behaviour |
|---|---|
| Bengaluru casual leave | Common policy and Karnataka addendum retrieved; 12 casual leave days returned from the fictional test dataset |
| Travel reimbursement | Expense policy retrieved; claim process answered with a source |
| Hotel reimbursement limit | Correctly states that the retrieved policy does not specify a limit |
| Medical insurance benefits | Correctly states that the retrieved compensation policy does not contain the requested details |
| Work from home | Attendance/WFH policy retrieved and cited |
| Notice period | Exit policy retrieved and cited |
| General company policies | Handbook information retrieved |
| Missing work location | Asks the employee to provide a work location |
| Delhi NCR | Requests clarification rather than guessing the jurisdiction |
| Personal remaining leave balance | Explains that policy PDFs do not contain individual leave usage/balance records |

The query-understanding test set also verified all six category labels: `leave`, `expense`, `attendance_wfh`, `compensation`, `exit`, and `handbook`.

## Current limitations

- Streamlit chat history is maintained in session state for display; prior turns are not yet passed into the LangGraph model as conversational memory.
- The application has no employee authentication or employee-profile database.
- Personal leave balances and leave usage cannot be answered because employee-specific records are not connected.
- Retrieval quality depends on correct PDF filename/category/state metadata and the content available in the PDFs.
- The application is a local development prototype, not a production-secured HR system.

## Phase 2 — planned enhancements

Phase 2 is intentionally deferred until after Phase 1:

1. SQLite employee database with employee ID, department, and work location.
2. Employee ID-based work-location lookup.
3. Personal employee data integration, such as leave balances, when a suitable source is available.
4. LangGraph checkpointing and persistent conversation memory.
5. Better follow-up question handling.
6. Retrieval evaluation, relevance filtering/reranking, and observability.
7. Authentication, authorization, deployment, and production hardening.

## Security

- Keep `.env` out of Git.
- Do not commit API keys, local Chroma database files, or employee records.
- The current dataset is fictional and intended for development/testing.

## License

No license has been added yet. All rights to the project remain with the repository owner unless a license is added.
