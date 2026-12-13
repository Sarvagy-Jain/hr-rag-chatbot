<<<<<<< HEAD
# HR RAG Chatbot – Development Session Context

**Project:** TechNova HR Assistant  
**GitHub Repository:** https://github.com/SarvagyJain/hr-rag-chatbot  
**Local Project Path:** `D:\Projects\hr-rag-chatbot`  
**Current Development Stage:** Phase 1 – Core RAG Chatbot + Streamlit UI

---

# 1. Project Overview

We are building a location-aware HR RAG chatbot for a fictional company named **TechNova Solutions Pvt. Ltd.**

The chatbot allows employees to ask questions about company HR policies and receive answers based on internal HR policy PDFs.

### Main objectives

1. Answer employee questions using company HR documents.
2. Understand employee intent and HR policy categories using an LLM.
3. Identify Indian cities and map them to their corresponding states.
4. Retrieve both common HR policies and relevant state-specific policies.
5. Generate answers using retrieved documents only.
6. Provide source citations (PDF filename and page number).
7. Avoid hallucinations when information is unavailable.
8. Ask clarification questions when the work location is ambiguous or missing.
9. Provide a simple Streamlit chat interface.

**Important design principle:** The employee's work location determines the applicable policy, not their residential or home address.

---

# 2. Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.11 |
| Environment management | uv |
| LLM provider | Groq |
| LLM model | llama-3.3-70b-versatile |
| LLM framework | LangChain |
| Workflow orchestration | LangGraph |
| Embeddings | HuggingFace |
| Embedding model | BAAI/bge-small-en-v1.5 |
| Vector database | ChromaDB |
| PDF processing | PyPDFLoader / pypdf |
| Text splitting | RecursiveCharacterTextSplitter |
| Frontend | Streamlit |
| Future database | SQLite |

### Important technical decisions

- Use Groq for LLM inference.
- Use HuggingFace embeddings for document vectorization.
- Use ChromaDB for semantic retrieval.
- Use LangGraph to orchestrate query understanding, retrieval and answer generation.
- Keep the backend independent of Streamlit.
- Use Pydantic to validate structured LLM output.
- Use JSON mode for query understanding because Groq tool-based structured output previously returned a tool-calling error.

---

# 3. Dataset Information

The project uses fictional HR policy PDFs created for RAG development and testing.

### Dataset composition

- 6 common HR policy PDFs.
- 11 location-specific policy addenda.
- 17 PDFs in total.
- README and evaluation questions.

### Supported locations

| State / UT | Example cities |
|---|---|
| Delhi | New Delhi |
| Haryana | Gurugram, Faridabad |
| Uttar Pradesh | Noida, Ghaziabad |
| Karnataka | Bengaluru |
| Maharashtra | Mumbai, Pune |
| Telangana | Hyderabad |
| Rajasthan | Jaipur, Kota |
| Madhya Pradesh | Bhopal, Indore |
| Tamil Nadu | Chennai |
| Odisha | Bhubaneswar |
| West Bengal | Kolkata |

### Important location rules

- Delhi NCR must not be considered a single state.
- Gurugram and Faridabad belong to Haryana.
- Noida and Ghaziabad belong to Uttar Pradesh.
- Delhi is a separate Union Territory.
- Employee work location determines the applicable policy.
- Common policy and the relevant state-specific addendum should be retrieved together.

**Legal disclaimer:** Leave entitlements in the dataset are fictional company-policy examples for RAG testing. They are not verified statutory entitlements or legal advice. A real deployment requires HR/legal verification.

---

# 4. Local Development Setup

Project directory:

`D:\Projects\hr-rag-chatbot`

Use Windows PowerShell and execute commands from the project root.

### Environment management

Use `uv` consistently.

Correct:
```powershell
uv run python -m src.test_graph
```

Incorrect for this project:
```powershell
python .\src\test_graph.py
```

The project uses a `.venv` managed by uv. Avoid accidentally running scripts with Anaconda's base Python.

### Environment variables

The `.env` file is located in the project root.

```env
GROQ_API_KEY=your_actual_groq_api_key
```

Never commit `.env` to GitHub or share the actual API key.

### Main configuration – config.py

The configuration includes:

```python
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
CHROMA_DIR = DATA_DIR / "chroma_db"
DB_PATH = DATA_DIR / "employees.db"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

LLM_MODEL = "llama-3.3-70b-versatile"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

COLLECTION_NAME = "technova_hr"
```

---

# 5. Repository Structure

The project currently contains these main files:

```text
hr-rag-chatbot/
│
├── app.py
├── config.py
├── pyproject.toml
├── requirements.txt
├── .env
├── .gitignore
├── README.md
│
├── data/
│   ├── raw/
│   │   └── HR policy PDFs
│   │
│   └── chroma_db/
│
└── src/
    ├── __init__.py
    │
    ├── ingest_pdfs.py
    ├── metadata_map.py
    ├── ingest.py
    ├── vectorstore.py
    │
    ├── query_understanding.py
    ├── rag.py
    ├── graph.py
    │
    ├── test_search.py
    ├── test_query_understanding.py
    ├── test_graph.py
    ├── explore_dataset.py
    └── check_setup.py
```

Note: This is the intended current structure based on development so far. Verify the actual repository before assuming every file has been committed.

---

# 6. Work Completed So Far

## 6.1 PDF ingestion

Implemented:
- PDF loading.
- Metadata extraction.
- Text chunking.
- Embedding generation.
- ChromaDB storage.

Metadata includes:
- filename
- category
- scope
- state
- version
- effective date
- page

Common policies use:
```python
scope = "common"
state = "ALL"
```

Location-specific policies use:
```python
scope = "location"
state = "Karnataka"  # Example
```

The `metadata_map.py` file detects state and category based on PDF filenames, with support for manual overrides.

## 6.2 Vector database

Implemented in:

`src/vectorstore.py`

Functions:
- `get_embeddings()`
- `get_vectorstore()`
- `retrieve_documents()`

Retrieval logic:
1. Retrieve common policy chunks matching the category.
2. Retrieve location-specific chunks matching the employee's state and category.
3. Combine both sets.
4. Remove exact duplicate chunks.
5. Return the retrieved documents.

Current default retrieval count:

```python
k = 4
```

This means up to four common and four location-specific chunks can be retrieved.

## 6.3 AI query understanding

Implemented in:

`src/query_understanding.py`

Uses:
- ChatGroq
- Pydantic
- JSON response mode

The `QueryDetails` model extracts:

```python
location
state
category
intent
needs_clarification
```

Supported categories:

```python
leave
expense
attendance_wfh
compensation
exit
handbook
```

### Successful test

Question:

"I work in Bengaluru. How many casual leaves do I get?"

AI output:

```python
{
    'location': 'Bengaluru',
    'state': 'Karnataka',
    'category': 'leave',
    'intent': 'Inquiry about number of casual leaves',
    'needs_clarification': False
}
```

The LLM performs city-to-state mapping instead of relying on a manually maintained city dictionary.

Important: The output must still be validated against supported states and categories. AI-based mapping should not be treated as infallible.

## 6.4 RAG response generation

Implemented in:

`src/rag.py`

The basic RAG pipeline:
1. Understand query.
2. Check clarification requirement.
3. Retrieve documents.
4. Prepare context.
5. Call Groq.
6. Return answer and source information.

The answer-generation prompt instructs the model to:
- Use only retrieved policy context.
- Avoid inventing policy information.
- Say when the information is unavailable.
- Cite supporting sources.

## 6.5 LangGraph orchestration

Implemented in:

`src/graph.py`

Main workflow:

```text
START
  |
  v
Understand Query
  |
  v
Check Location
  |
  +------ Ambiguous / Missing
  |              |
  |              v
  |       Clarification
  |              |
  |              v
  |             END
  |
  v
Retrieve Documents
  |
  v
Check Documents
  |
  +------ No Documents
  |              |
  |              v
  |        No Documents Response
  |              |
  |              v
  |             END
  |
  v
Generate Answer
  |
  v
END
```

Main nodes:
- `understand_node`
- `retrieve_node`
- `generate_node`
- `clarification_node`
- `no_documents_node`

Conditional routing:
- `check_location`
- `check_documents`

Public function:

```python
ask_hr(question, employee_location=None)
```

This function is intended to be the single backend entry point used by Streamlit.

### Successful LangGraph test

Command:

```powershell
uv run python -m src.test_graph
```

Actual generated answer:

"You are entitled to 12 casual leave days per calendar year. This matches both the common company baseline and the Karnataka location addendum, and casual leave does not carry forward."

The output cited the common policy and Karnataka addendum.

This confirmed that the end-to-end LangGraph pipeline was working.

## 6.6 Source deduplication

The retrieval function was updated to remove exact duplicate chunks.

The `generate_node()` function was also updated to group chunks by PDF filename and page.

This allows source references to represent unique document-page combinations rather than individual chunks.

The final `generate_node()` implementation was tested successfully.

---

# 7. Current Streamlit Implementation

A Streamlit application was created in:

`app.py`

Features implemented:
- Application title and description.
- Employee work-location input in the sidebar.
- Chat input.
- User and assistant message display.
- Loading indicator.
- Expandable policy source references.
- Clear conversation button.
- Basic exception handling.
- Calls `ask_hr()` from `src.graph`.

### Run the application

```powershell
uv add streamlit
```

Then:

```powershell
uv run streamlit run app.py
```

Default local URL:

`http://localhost:8501`

### Important limitation

The current Streamlit implementation stores chat messages in `st.session_state`.

However, this is only UI chat history.

Previous questions and answers are not yet passed into the LLM as conversational context.

True conversation memory is intentionally deferred to Phase 2.

The Streamlit application was provided as an implementation, but its complete end-to-end testing and finalization still need to be confirmed.

---

# 8. Current Known Issue: Category Classification

During expense reimbursement testing, the following error occurred:

```text
ValidationError: 1 validation error for QueryDetails

category

Input should be 'leave', 'expense',
'attendance_wfh', 'compensation', 'exit' or 'handbook'

input_value='travel reimbursement'
```

### Root cause

The LLM returned:

```python
category = "travel reimbursement"
```

But the Pydantic Literal field only accepts fixed category values.

### Required fix

Update the prompt in `query_understanding.py` to enforce exact category values.

Classification rules:

```text
leave:
casual leave, sick leave, earned leave,
annual leave, leave balance, holidays.

expense:
travel reimbursement, food expenses,
accommodation claims, expense limits,
bills, reimbursements, business travel.

attendance_wfh:
attendance, work from home, working hours,
late arrival, work schedule.

compensation:
salary, bonus, benefits, insurance,
allowances.

exit:
resignation, notice period, termination,
full and final settlement.

handbook:
general company policies.
```

Explicit instruction:

"Return ONLY one of the following exact category values: leave, expense, attendance_wfh, compensation, exit, handbook. Never return descriptive category names."

### Further improvement recommended

Do not rely only on prompt instructions.

Implement category normalization and validation before constructing the Pydantic model.

For example:

```python
CATEGORY_ALIASES = {
    "travel reimbursement": "expense",
    "reimbursement": "expense",
    "travel expense": "expense",
    "salary policy": "compensation",
    "work from home": "attendance_wfh",
}
```

Use normalization as a fallback, while keeping the LLM responsible for understanding the question.

Also consider using a retry or controlled fallback if the LLM returns invalid JSON or an unsupported category.

**Status:** The category issue has been diagnosed and a prompt fix was proposed. Confirm whether it has been applied and test it before proceeding.

---

# 9. Phase 1 – Immediate Development Goals

The current priority is to finish the core chatbot and Streamlit UI.

Do not start Phase 2 until Phase 1 is properly tested.

## Priority 1: Stabilize query understanding

- Fix expense classification.
- Test all six supported categories.
- Test city-to-state mapping.
- Test missing location.
- Test Delhi NCR ambiguity.
- Ensure unsupported states are handled safely.

## Priority 2: Improve retrieval

- Verify category metadata for all PDFs.
- Check retrieval quality for all categories.
- Tune `k` based on testing.
- Add relevance filtering.
- Prevent irrelevant chunks from reaching the LLM.
- Ensure common + correct location-specific policies are retrieved.
- Consider retrieving fewer but more relevant chunks.

## Priority 3: Complete Streamlit

Potential UI improvements:
- Better chat layout.
- Sidebar for employee work location.
- Suggested questions.
- Clear conversation button.
- Expandable source citations.
- Better error messages.
- Display query-understanding information in a debugging/optional section.
- Responsive and clean design.

Keep Streamlit separate from the backend.

## Priority 4: End-to-end evaluation

Test these questions:

### Leave

"I work in Bengaluru. How many casual leaves am I entitled to in a calendar year? Do unused casual leaves carry forward?"

Expected:
- Identify Karnataka.
- Retrieve common + Karnataka policies.
- Answer based on PDFs.
- Cite sources.

### Expense

"I travelled to Mumbai for an official client meeting. What is the maximum amount I can claim for travel, food and accommodation? What documents do I need to submit for reimbursement?"

Expected:
- Classify as `expense`.
- Keep employee work state separate from trip destination.
- Retrieve expense policies.
- Cite supporting sources.

### Unsupported question

"I want to know my current remaining casual leave balance and the exact number of leaves I have taken this year. Can you provide these details?"

Expected:
- Do not invent personal leave balance.
- Explain that personal employee records are unavailable.

### Location mapping

"I am based in Gurugram. How many casual leaves am I entitled to?"

Expected:
- Identify Haryana.
- Retrieve common + Haryana addendum.

### Ambiguous location

"I work in Delhi NCR. What is my leave entitlement?"

Expected:
- Ask whether work location is Delhi, Gurugram/Faridabad or Noida/Ghaziabad.

### Unsupported location

"I work in a city/state not covered by the available policy PDFs. What is my leave entitlement?"

Expected:
- Do not invent a location-specific policy.
- Use common policy only if it genuinely applies.
- Clearly disclose missing location-specific information.

## Priority 5: Documentation

Finalize README.md with:
- Project overview.
- Architecture diagram.
- Tech stack.
- Installation instructions.
- Environment setup.
- Dataset details.
- How to run ingestion.
- How to launch Streamlit.
- Sample questions.
- Example outputs.
- Limitations.
- Future enhancements.

---

# 10. Phase 2 – Future Enhancements

These features are intentionally postponed until Streamlit and Phase 1 are complete.

## 10.1 SQLite Employee Database

Create an employee database with fields such as:

```text
employee_id
employee_name
department
work_location
state
```

The database will store employee profiles.

## 10.2 Employee ID-Based Location Lookup

Future interaction:

```text
Employee: EMP1001

Chatbot:
Welcome! Your registered work location is Bengaluru.

Employee:
How many casual leaves do I get?

Chatbot:
Retrieves Karnataka + common leave policies.
```

The employee should not need to mention their work location every time.

The employee's registered work location should take priority over a location guessed from the question.

## 10.3 Conversation Memory

Introduce LangGraph conversation persistence.

Potential implementation:
- `thread_id` for conversation identification.
- LangGraph checkpointer.
- SQLite or another suitable persistence backend.
- Context retention across messages.
- Follow-up question understanding.

Example:

```text
Employee:
How many casual leaves do I get?

Chatbot:
You get 12 casual leave days.

Employee:
Can they be carried forward?

Chatbot:
According to the applicable policy, they cannot be carried forward.
```

The chatbot should understand the follow-up without requiring the user to repeat the original question.

## 10.4 Advanced Retrieval

Possible enhancements:
- Hybrid search.
- Metadata filtering.
- Reranking.
- Relevance thresholds.
- Better chunking strategies.
- Context compression.
- Retrieval evaluation.

## 10.5 Production Improvements

Potential future features:
- Employee authentication.
- Role-based access control.
- HR admin interface.
- Feedback collection.
- Logging and monitoring.
- Evaluation dashboard.
- Deployment to AWS.
- CI/CD.
- API layer using FastAPI if needed.

---

# 11. Important Development Preferences

When continuing this project, follow these preferences:

1. Keep explanations simple and practical.
2. Avoid lengthy theoretical explanations.
3. Generate more complete code in each development turn.
4. Prefer implementing multiple closely related changes together.
5. Always specify exact filenames.
6. Provide complete functions when replacing existing code.
7. Provide exact PowerShell commands.
8. Avoid unnecessary dependency additions.
9. Do not rewrite working code without a reason.
10. Test each stage before moving forward.
11. Do not assume that code has been executed successfully just because it was provided.
12. Do not modify GitHub directly unless explicitly requested.
13. Review the current repository before suggesting changes when possible.
14. Keep token usage efficient.

---

# 12. Instructions for the Next ChatGPT Session

You are continuing development of an existing HR RAG chatbot project.

Repository:

https://github.com/SarvagyJain/hr-rag-chatbot

The project already has:
- PDF ingestion.
- Metadata extraction.
- ChromaDB vector retrieval.
- AI query understanding using Groq.
- City-to-state mapping using an LLM.
- Basic RAG response generation.
- LangGraph orchestration.
- Source citations.
- Retrieval deduplication.
- An initial Streamlit application.

The last successful LangGraph test generated the correct Bengaluru/Karnataka casual leave answer using the common and Karnataka policy PDFs.

The most recent issue was invalid LLM category output (`travel reimbursement` instead of `expense`). A prompt-level fix was suggested but still needs verification.

### What to do first

1. Review the GitHub repository and current files.
2. Check whether the Streamlit application is running correctly.
3. Fix and test the expense category classification issue.
4. Complete end-to-end testing for leave, expense, unsupported questions and location ambiguity.
5. Improve retrieval relevance and source citations.
6. Finalize Streamlit.
7. Update README and project documentation.

**Do not start SQLite, employee ID lookup or conversation memory yet. These belong to Phase 2, after Phase 1 is complete.**

Work efficiently: provide larger, cohesive code implementations per turn, with simple explanations and exact commands.

The ultimate goal is to finish a working, demonstrable HR RAG chatbot before adding advanced features.
=======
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
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
