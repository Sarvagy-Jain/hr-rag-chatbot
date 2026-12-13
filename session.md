# Session Handoff — TechNova HR RAG Chatbot

Last updated: 2026-12-13

## 1. Project

- **Repository:** https://github.com/SarvagyJain/hr-rag-chatbot
- **Local project path:** `D:\Projects\hr-rag-chatbot`
- **Company in sample policies:** TechNova Solutions Pvt. Ltd.
- **Goal:** Build a location-aware HR chatbot that answers employee questions from internal HR policy PDFs, retrieves common and applicable location-specific policies, cites PDF filename/page, asks for clarification when needed, and does not invent unsupported information.

Employee **work location** determines applicable policy. Do not use a business travel destination as the employee's work location.

## 2. User development preferences

- Explain in simple, easy language.
- Prefer concise, practical instructions.
- Provide exact filenames, complete functions/files, and PowerShell commands.
- Prefer cohesive code updates over many tiny changes.
- Avoid rewriting working code without a reason.
- Use `uv run python -m src.module_name` from the project root.
- Do not assume code has been tested unless the user shares test output.
- Do not begin Phase 2 until the user explicitly moves to it.

## 3. Technology stack

- Python 3.11+
- uv
- LangChain
- LangGraph
- Groq: `llama-3.3-70b-versatile`
- Hugging Face embeddings: `BAAI/bge-small-en-v1.5`
- ChromaDB
- PyPDFLoader / pypdf
- RecursiveCharacterTextSplitter
- Streamlit
- Pydantic
- python-dotenv

## 4. Local setup

Project root:

`D:\Projects\hr-rag-chatbot`

Virtual environment is managed by uv. Activate manually in PowerShell if desired:

```powershell
.venv\Scripts\Activate.ps1
```

Or run commands without activation using `uv run`.

Root `.env`:

```env
GROQ_API_KEY=your_actual_key
```

Never commit `.env` or expose the API key.

Useful commands:

```powershell
cd D:\Projects\hr-rag-chatbot
uv sync
uv run python -m src.ingest
uv run python -m src.test_query_understanding
uv run python -m src.test_graph
uv run streamlit run app.py
```

## 5. Dataset and location coverage

The fictional test dataset contains common HR policy PDFs and state-specific addenda. Supported location coverage:

- Delhi
- Haryana
- Uttar Pradesh
- Karnataka
- Maharashtra
- Telangana
- Rajasthan
- Madhya Pradesh
- Tamil Nadu
- Odisha
- West Bengal

Delhi NCR must not be treated as one state:
- Delhi
- Gurugram / Faridabad → Haryana
- Noida / Ghaziabad → Uttar Pradesh

The policy values are fictional RAG test data, not verified legal/statutory advice.

## 6. Phase 1 implementation status

### PDF ingestion and vector database
Implemented:
- PDF loading with PyPDFLoader.
- Page-level documents and page metadata.
- Filename-based metadata extraction.
- Metadata fields include filename, category, scope, state, version, effective_date, page.
- Chunking using RecursiveCharacterTextSplitter.
- Hugging Face embeddings.
- Persistent ChromaDB collection.
- Build script recreates the collection from PDFs.

### Query understanding
File: `src/query_understanding.py`

Implemented:
- Groq JSON-mode query understanding.
- Pydantic `QueryDetails`.
- Fields: location, state, category, intent, needs_clarification.
- Six allowed categories:
  - `leave`
  - `expense`
  - `attendance_wfh`
  - `compensation`
  - `exit`
  - `handbook`
- Category normalization and aliases to map descriptive model output to valid category labels.
- City-to-state interpretation.
- Employee profile work location takes priority when supplied.
- Missing or ambiguous location triggers clarification.
- Delhi NCR is treated as ambiguous.

Category normalization was tested after fixing the `attendance_wfh` underscore/space issue.

### Retrieval
File: `src/vectorstore.py`

Implemented:
- `get_embeddings()`
- `get_vectorstore()`
- `retrieve_documents(query, details, k=4)`
- Common policy retrieval filtered by common scope and category.
- Location addendum retrieval filtered by location scope, state, and category.
- Exact duplicate chunk removal.

Important metadata observation:
- The current filename-based metadata mapping defaults location addenda to category `leave`.
- Common expense, compensation, attendance/WFH, exit, and handbook documents are classified from their filenames.
- Verify metadata when adding or renaming PDFs. Incorrect metadata can cause correct queries to retrieve no documents.

### LangGraph
File: `src/graph.py`

Implemented workflow:
1. `understand_node`
2. `check_location`
3. `retrieve_node`
4. `check_documents`
5. `generate_node`
6. `clarification_node`
7. `no_documents_node)

Public entry point:

```python
ask_hr(question: str, employee_location: str = None)
```

The generation node groups retrieved chunks by PDF filename and page. It retains all retrieved chunk text in the LLM context but displays only one source reference per unique PDF-page pair.

### Streamlit
File: `app.py`

Implemented:
- Employee work-location input in sidebar.
- Chat input and chat messages.
- Calls `ask_hr(question, employee_location=...)`.
- Markdown answer display.
- Expandable source references.
- Clear conversation button.
- Session-state chat history for UI display.

Important limitation: prior chat turns are not passed to LangGraph. Actual conversation memory is a Phase 2 feature.

## 7. End-to-end tests run locally

The user shared successful output for these scenarios:

1. Bengaluru casual leave:
   - Location → Karnataka.
   - Category → leave.
   - Answer: 12 casual leave days/year in fictional policy dataset.
   - Common leave policy + Karnataka addendum cited.

2. Travel reimbursement:
   - Category → expense.
   - Expense policy retrieved.
   - Answer included documentation, claim submission window, approvals, and payment timing as stated in the fictional PDF.

3. Hotel reimbursement limit:
   - Correctly said the retrieved expense policy did not specify a hotel limit.

4. Medical insurance:
   - Category → compensation.
   - Correctly said the retrieved compensation policy did not contain the requested details.

5. WFH:
   - Category → attendance_wfh.
   - Attendance/WFH policy retrieved and cited.

6. Notice period:
   - Category → exit.
   - Exit policy retrieved and cited.

7. Handbook:
   - Category → handbook.
   - Handbook content retrieved and cited.

8. Missing location:
   - Asked the employee to provide work location.

9. Delhi NCR:
   - Asked for clarification instead of guessing jurisdiction. The current wording is generic; a more explicit Delhi/Haryana/Uttar Pradesh clarification is an optional polish item, not a blocker.

10. Personal remaining leave balance:
    - Correctly explained that PDFs contain annual entitlements but not the employee's personal leave usage/balance.
    - Did not invent an individual balance.

Query-understanding test output verified all six categories. Compensation classification should have its own explicit regression case if the test file does not already include it.

## 8. Decisions — do not undo

- Do not add a separate personal-leave-balance routing node now. The existing grounded RAG answer already handles this case acceptably.
- Do not add SQLite, employee ID lookup, or conversation memory in Phase 1.
- Do not introduce the earlier 5% annual electricity growth assumption from unrelated discussions into this project.
- Keep `.env`, ChromaDB, and employee database files out of Git.
- Do not claim that fictional policy values are real legal entitlements.

## 9. Phase 1 closeout checklist

- [x] PDF ingestion and metadata.
- [x] Chunking, embeddings, ChromaDB.
- [x] Query understanding and category normalization.
- [x] Location/state resolution and clarification.
- [x] Common + applicable location retrieval.
- [x] LangGraph workflow.
- [x] Grounded answer generation.
- [x] Unique PDF-page source display.
- [x] Streamlit chat interface.
- [x] Local end-to-end tests for key categories and edge cases.
- [ ] Verify the final local app.py and source files are synchronized with GitHub.
- [ ] Verify GitHub README and this session handoff are current.
- [ ] Run the final tests from a clean clone/environment if possible.

The backend and UI have been run locally. The final GitHub synchronization and clean-clone verification are the remaining release hygiene steps.

## 10. Phase 2 — intentionally deferred

1. SQLite employee database: employee_id, employee_name, department, work_location, state.
2. Employee ID-based work-location lookup.
3. Employee-specific leave records/balances from an authoritative source.
4. LangGraph checkpointer and persistent conversation memory using thread_id.
5. Follow-up question handling.
6. Hybrid retrieval, reranking, relevance thresholds, context compression.
7. Authentication, authorization, HR admin functions, feedback, logging/monitoring.
8. Deployment, CI/CD, and production hardening.

## 11. Next session starting point

1. Confirm the local project files and GitHub branch are synchronized.
2. Run:
   `uv run python -m src.test_query_understanding`
3. Run:
   `uv run python -m src.test_graph`
4. Run:
   `uv run streamlit run app.py`
5. Fix only reproducible Phase 1 issues; avoid unnecessary refactoring.
6. Once clean-clone verification is complete, mark Phase 1 closed and start Phase 2 only when requested.
