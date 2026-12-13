# HR RAG Chatbot — Development Handoff

**Purpose:** This file is the source of truth for continuing development in a new ChatGPT account/session. Read it before changing code.

- **Repository:** https://github.com/SarvagyJain/hr-rag-chatbot
- **Local Windows path:** `D:\Projects\hr-rag-chatbot`
- **Default branch:** `main`
- **Company in sample policy data:** TechNova Solutions Pvt. Ltd. (fictional)
- **Current stage:** Phase 1 implementation is substantially complete. Do the final post-sync verification before beginning Phase 2.

---

## 1. Project goal

Build a location-aware HR policy RAG chatbot. Employees ask questions in natural language; the system understands the HR topic and work location, retrieves relevant common and state-specific policy PDF chunks, and generates a grounded answer with PDF/page references.

Core requirements:
1. Use an LLM for query understanding rather than maintaining a large manual city/state or keyword mapping.
2. Use the employee's **work location** to select location-specific policy. A travel destination is not the employee's work location.
3. Retrieve both common policy and the relevant state addendum where applicable.
4. Answer only from retrieved policy content. If a limit or rule is not present, say it is not specified rather than inventing it.
5. Ask for clarification when the location is missing or ambiguous.
6. Show source PDF filenames and page numbers.
7. Provide a simple Streamlit chat UI.

**Important:** The policy PDFs are fictional project/test data. Do not present their contents as verified legal entitlements or real company policy.

## 2. Technology stack

- Python (project was developed with Python 3.13 locally; code should remain compatible with Python 3.11+ where practical)
- `uv` for environment and dependency management
- LangChain and LangGraph
- Groq chat model: `llama-3.3-70b-versatile`
- Pydantic for structured query details
- Hugging Face embeddings: `BAAI/bge-small-en-v1.5`
- ChromaDB for vector storage
- PyPDFLoader / pypdf for PDF ingestion
- RecursiveCharacterTextSplitter
- Streamlit for the UI
- python-dotenv for environment variables

## 3. Phase 1 — implemented functionality

The following pieces were implemented during Phase 1:

### A. Document ingestion and vector store
- HR policy PDFs are loaded and split into chunks.
- Chunk metadata is retained to support filtering and source references (including filename/page and policy scope/category/state where available).
- Text embeddings are generated using `BAAI/bge-small-en-v1.5`.
- ChromaDB persists the indexed chunks locally.
- Retrieval is designed to include common policy content plus the relevant state-specific content and deduplicate exact duplicate chunks.

### B. Query understanding
- Pydantic model `QueryDetails` represents the structured query result.
- Groq is used to extract/understand location, state, HR category, intent, and whether clarification is needed.
- JSON mode and Pydantic JSON validation are used for structured output.
- Supported categories:
  - `leave`
  - `expense`
  - `attendance_wfh`
  - `compensation`
  - `exit`
  - `handbook`
- Category aliases/normalization were added to avoid invalid model labels such as free-form variants of travel reimbursement.
- City/state interpretation is LLM-assisted. Delhi NCR can be ambiguous (Delhi, Haryana locations such as Gurugram/Faridabad, or Uttar Pradesh locations such as Noida/Ghaziabad), so clarification is appropriate when the actual work location is not clear.

### C. LangGraph workflow
The graph includes the main stages:
- understand the user's question;
- check whether location clarification is required;
- retrieve relevant policy chunks;
- check whether useful documents were found;
- generate a grounded response with source references;
- return clarification or a no-relevant-documents response when needed.

The public entry point used by the UI/tests is:
`ask_hr(question, employee_location=None)`.

Do not assume the UI's chat history is persistent LLM memory. In Phase 1, Streamlit keeps message history in session state for display; previous turns are not necessarily passed back into the graph as conversation context.

### D. Streamlit UI
- Sidebar work-location input.
- Chat interface.
- Message history in Streamlit session state.
- Expandable source display.
- Clear-conversation control.

### E. Test coverage and previously observed results
The user previously ran local tests and shared successful outputs for examples including:
- Bengaluru casual leave: retrieved common leave policy and Karnataka addendum; answer stated 12 casual leave days/calendar year, with no carry-forward, based on the fictional PDFs.
- Travel reimbursement procedure: relevant policy retrieved.
- Hotel reimbursement limit: system correctly stated that the limit was not specified in the available policy text.
- Medical insurance: correctly stated that details were not specified.
- WFH, notice period, and handbook questions: relevant policy content retrieved.
- Missing location: clarification requested.
- Delhi NCR: ambiguity clarification requested.
- Personal remaining leave balance: system correctly explained that personal usage/balance records are not in the policy PDFs and did not invent a balance.

These are previously reported test outcomes, **not a claim that all tests were rerun after the latest Git merge**. Run the current local tests before starting new feature work.

## 4. Repository and important files

Repository: https://github.com/SarvagyJain/hr-rag-chatbot

Important files known from the development history:
- `app.py` — Streamlit application.
- `config.py` — configuration and environment/model settings.
- `src/query_understanding.py` — structured query understanding and category normalization.
- `src/vectorstore.py` — document loading/indexing/retrieval logic.
- `src/graph.py` — LangGraph workflow and grounded answer generation.
- `src/rag.py` — RAG-related implementation/module used in the project.
- `src/test_query_understanding.py` — query-understanding regression tests.
- `src/test_graph.py` — graph/end-to-end test scenarios.
- `src/test_rag.py` — RAG tests.
- `README.md` — project overview and setup documentation.
- `session.md` — this handoff.

Inspect the actual current repository tree and code before assuming a function signature or changing an implementation. Do not recreate files that already exist.

## 5. Local setup (Windows PowerShell)

From the project root:

```powershell
cd D:\Projects\hr-rag-chatbot
```

If the virtual environment already exists, it can be activated with:

```powershell
.venv\Scripts\Activate.ps1
```

The project has been run using `uv run`, which is also the preferred simple option:

```powershell
uv sync
```

Set the required Groq API key in the local `.env` file, using the variable name expected by the current `config.py` (historically `GROQ_API_KEY`). Never paste the key into source code or commit it.

Run modules from the repository root using module syntax, for example:

```powershell
uv run python -m src.test_query_understanding
uv run python -m src.test_graph
uv run python -m src.test_rag
```

Run the Streamlit app using:

```powershell
uv run streamlit run app.py
```

If a test module does not support direct module execution, inspect its current contents and use the invocation documented in README rather than guessing.

**Hugging Face note:** An unauthenticated Hub warning was previously observed. It was informational; model downloads/loads worked. An `HF_TOKEN` may help with rate limits but is not necessarily required.

## 6. Data and local environment safety

- Do not commit `.env`, API keys, credentials, virtual environments, Python caches, or local ChromaDB persistence files.
- Check `.gitignore` before staging files.
- Expected ignore patterns should include at least `.env`, `.venv/`, `__pycache__/`, `*.py[cod]`, and the actual local Chroma persistence directory (historically under `data/chroma_db/`; verify the current configured path).
- Do not delete or rebuild the Chroma database unless indexing changes require it and the user agrees.
- Preserve existing local changes. Do not use destructive Git commands such as `git reset --hard` or broad restore commands.

## 7. Git synchronization status and next Git check

The user encountered merge conflicts after committing local files that also existed on GitHub. The conflict was resolved and the resulting history shown by the user was:

```text
*   1e2bf43 (HEAD -> main) Complete Phase 1 HR RAG chatbot
|\
| * d62be86 (origin/main) Fix graph context assembly for Python 3.11 compatibility
| * b694a2f Add common and location-aware HR policy retrieval
| * 8e454af Document TechNova HR RAG chatbot Phase 1
| * c408e89 Add Phase 1 project handoff and Phase 2 roadmap
| * f38e876 Add end-to-end LangGraph test scenarios
| * d36bcbc Add query understanding regression tests
| * 6f40067 Add Streamlit HR assistant interface
```

The user subsequently ran `git diff origin/main..HEAD --stat`, which showed 10 changed files ready to push, then said they had completed `git push origin main`. The final post-push `git status` output was not shared, so the new session must verify rather than assume synchronization.

Start with:

```powershell
git status
git log --oneline --graph --decorate -8
git fetch origin
git status
```

If the working tree is clean and `main` is up to date with `origin/main`, Git synchronization is complete. If not, inspect the exact status and commit graph before taking action. Do not repeat the earlier blind add/commit/pull sequence.

## 8. Phase 1 closure checklist — do this before Phase 2

1. Confirm Git working tree is clean and local `main` is synchronized with `origin/main`.
2. Inspect `.gitignore` and confirm secrets and local vector database are excluded.
3. Review current README setup commands against the actual project.
4. Run the query-understanding tests.
5. Run graph and RAG tests.
6. Launch Streamlit and manually test at least:
   - a location-specific leave question (e.g. Bengaluru/Karnataka);
   - a common-policy question;
   - an expense/reimbursement question;
   - a missing or ambiguous location;
   - a question whose answer is absent from the PDFs.
7. Confirm sources show the correct PDF filename/page and that unsupported details are not invented.
8. Fix only genuine bugs found in these checks. Avoid broad refactoring.

The project is implementation-complete for Phase 1, but the post-merge regression/launch verification above is the next practical task.

## 9. Phase 2 roadmap — planned, not yet implemented

Do not start Phase 2 until the Phase 1 closure checklist is complete.

### Phase 2A — employee database and identity context
- Add a small SQLite database for employee records.
- Suggested initial fields: `employee_id`, `employee_name`, `department`, `work_location`, `state`.
- Add an employee-ID lookup so the employee's registered work location is obtained from trusted employee data rather than asking the user to type it every time.
- Use the resolved work location as the policy retrieval context.
- Decide how the user supplies/authenticates the employee ID; do not treat a plain unverified ID as secure authentication.

### Phase 2B — personal employee records
- Add employee-specific records such as leave entitlement, leave used, and leave balance only when a reliable source of truth is defined.
- Keep personal transactional data separate from static HR policy PDFs.
- Enforce employee-level access so one employee cannot retrieve another employee's records.
- Do not fabricate balances or infer them from policy documents.

### Phase 2C — conversation memory and follow-ups
- Add LangGraph checkpointing/persistent conversation state with a stable `thread_id`.
- Pass relevant prior turns into follow-up resolution.
- Keep user/session data isolated.
- Distinguish UI message history from actual model/graph conversation memory.

### Later improvements (after the core Phase 2 work)
- Retrieval relevance thresholds, hybrid search, reranking, and context compression.
- Authentication and role-based access control.
- HR admin workflows and feedback.
- Logging, monitoring, evaluation, and deployment (for example AWS) with secrets managed securely.
- CI/CD and production hardening.

## 10. Development rules for the next session

1. First inspect the current GitHub repository and relevant source files. This handoff is context, not a substitute for the actual code.
2. Do not assume the local files and GitHub files are identical until Git status/log confirm it.
3. Do not rewrite working Phase 1 code just to make it look cleaner.
4. Do not add a separate personal-leave-balance routing node merely for the sake of handling balance questions. The existing grounded response correctly says when personal records are unavailable; Phase 2 should add a real employee data source.
5. Keep changes incremental and explain exactly which file(s) need changing.
6. Prefer complete, practical code and exact PowerShell commands. Keep explanations simple and avoid unnecessary complexity.
7. Run the relevant tests after each meaningful change; report clearly when a test has not been run.
8. Never expose API keys or commit local secrets.
9. Treat employee location as work location, not travel destination.
10. Keep Phase 1 stable while adding Phase 2 capabilities.

---

## 11. First instruction for the next ChatGPT session

Start by reading this file and inspecting the latest repository state:

https://github.com/SarvagyJain/hr-rag-chatbot

Then ask the user to share the output of:

```powershell
git status
git log --oneline --graph --decorate -8
```

If the repository is synchronized, proceed with the **Phase 1 closure checklist**. Once that is complete, begin Phase 2A (SQLite employee database and employee-ID-based work-location lookup). Do not jump straight into coding before confirming the current source files and Phase 1 test status.
