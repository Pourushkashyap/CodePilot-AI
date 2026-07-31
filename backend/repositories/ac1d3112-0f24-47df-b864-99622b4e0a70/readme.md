# Self-Healing Debugger

An autonomous multi-agent system that detects, diagnoses, patches, and tests bugs in Python code — built with **LangGraph**, **FastAPI**, and **React**. When a patch touches a sensitive file, the system pauses and asks for human approval before applying it.

> Paste in buggy Python code, and the agent pipeline takes it from a raw traceback to a tested, applied fix — with a human approval gate for high-risk changes.

---

## What it does

Traditional debugging is manual: read the traceback, find the bug, write a fix, test it, and hope nothing else broke. This project automates that entire loop using a graph of specialized LLM agents, each responsible for exactly one step — detection, diagnosis, patch generation, validation, sandboxed testing, regression checking, risk classification, and (conditionally) human approval — before the fix is written back to disk.

## Architecture

```
run_project
     │
     ▼
detect_error → source_context → diagnosis → retriever → patch_generator
                                                              │
                                                              ▼
                                                          validation
                                                        ↙          ↘
                                                 (invalid)        (valid)
                                                     │               │
                                              patch_generator    sandbox_test
                                              (retry, max 3)         │
                                                                     ▼
                                                              regression_test
                                                                     │
                                                                     ▼
                                                            regression_analysis
                                                          ↙       │        ↘
                                                     (retry)   (pass)    (fail)
                                                        │         │         │
                                                 patch_generator  │       __end__
                                                              risk_classifier
                                                            ↙              ↘
                                                      (low risk)      (high risk)
                                                          │                │
                                                     apply_patch    human_approval
                                                          │            ↙      ↘
                                                       __end__   (approve)  (reject)
                                                                     │          │
                                                                apply_patch  __end__
                                                                     │
                                                                  __end__
```

### Agents

| Agent | Responsibility |
|---|---|
| `run_project` | Executes the target script and captures stdout/stderr/exit code |
| `detect_error` | Parses the raw traceback into a structured `ErrorReport` (type, message, file, line, function) |
| `source_context` | Uses Python's `ast` module to isolate exactly the failing function's source code |
| `diagnosis` | LLM reasons about *why* the error occurred and identifies the root cause |
| `retriever` | AST-based DFS traversal to pull in code for every function called by the failing one (bounded depth, cycle-safe) |
| `patch_generator` | LLM generates a complete replacement for the failing function only |
| `validation` | Static checks: valid syntax, unchanged function signature, no dangerous calls (`eval`, `os.system`, etc.) |
| `sandbox_test` | Applies the patch in an isolated temp copy of the project and re-runs the entry file |
| `regression_test` | Runs the project's `pytest` suite (if any) against the patched sandbox |
| `regression_analysis` | LLM synthesizes all results into a final `PASS` / `RETRY` / `FAIL` decision |
| `risk_classifier` | Flags patches to sensitive-sounding files (`auth`, `payment`, `login`, etc.) as high risk |
| `human_approval` | Pauses graph execution (`interrupt()`) and waits for a human decision on high-risk patches |
| `apply_patch` | Backs up the original file, then writes the validated fix back to disk |

### Safety mechanisms

- **Retry cap** — a maximum of 3 patch attempts before the pipeline gives up and reports `FAIL`, preventing infinite loops
- **Sandboxed execution** — every patch is tested in an isolated copy of the project before it ever touches the real file
- **Static validation** — rejects patches with altered function signatures, syntax errors, or unsafe API calls
- **Risk-based human-in-the-loop** — high-risk file changes require explicit approval; low-risk changes apply automatically
- **Backup before write** — the original file is backed up (`.bak`) before any patch is applied

---

## Tech stack

**Agent pipeline**
- [LangGraph](https://langchain-ai.github.io/langgraph/) — StateGraph orchestration, conditional routing, checkpointing, `interrupt()` for human-in-the-loop
- [LangChain](https://python.langchain.com/) — LLM wrapper and structured output
- Google Gemini (`gemini-2.5-flash`) — diagnosis, patch generation, and regression analysis
- Python `ast` module — code parsing, function extraction, and safe AST-based patch application (no regex-based code editing)

**Backend**
- FastAPI — REST API wrapping the compiled LangGraph graph
- `MemorySaver` checkpointer — persists graph state so paused (interrupted) runs can be resumed

**Frontend**
- React — controlled components for code input and live pipeline status
- Tailwind CSS — dark theme UI

---

## Project structure

```
self-healing-debugger/
├── backend/
│   ├── app.py          # FastAPI endpoints (/api/debug, /api/approve)
│   ├── graph.py         # LangGraph StateGraph definition, all agent nodes
│   └── sample.py         # Example buggy file for testing
└── frontend/
    └── src/
        └── App.jsx        # React UI
```

---

## Setup

### Backend

```bash
cd backend
python -m venv debuggerenv
debuggerenv\Scripts\activate        # Windows
pip install fastapi uvicorn langgraph langchain-google-genai python-dotenv

# add your Gemini API key to a .env file:
# GOOGLE_API_KEY=your_key_here

uvicorn app:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the local dev server URL in your browser (Vite typically serves on `http://localhost:5173`).

---

## Usage

1. Paste a buggy Python snippet into the editor panel.
2. Set a filename — use a plain name (`sample.py`) for the automatic low-risk path, or a path containing a sensitive keyword (`auth/login.py`) to trigger the human-approval flow.
3. Click **Run debug agent** and watch the pipeline trace light up step by step.
4. Review the detected error, diagnosis, and proposed patch as they stream in.
5. If the patch is flagged high risk, approve or reject it before it's applied.

### Example

**Input** (`sample.py`):
```python
def divide(a, b):
    return a / b

print(divide(10, 0))
```

**Result:** `ZeroDivisionError` detected → root cause diagnosed → patch generated with explicit zero-handling → validated → tested in sandbox (passed) → applied.

---

## Known limitations

- **Python only** — error parsing (`traceback` regex), code parsing (`ast` module), and execution (`subprocess.run(["python", ...])`) are all Python-specific. Other languages are not currently supported.
- **Single error per run** — the pipeline resolves one detected error at a time; it doesn't yet loop to catch a second error that a fix might reveal.
- **No dedicated test-quality check** — a patch that avoids crashing but silently changes program behavior (e.g., returning `inf` instead of raising an exception) can still pass, since the pipeline currently checks "does it crash," not "does it preserve intended behavior."

## Future work

- **Multi-language support** via [tree-sitter](https://tree-sitter.github.io/tree-sitter/) instead of Python's `ast` module, plus language-aware error parsing and execution
- **Behavior-preservation agent** to catch cases where a fix technically works but changes the function's contract
- **Multi-error loop** — re-run detection after applying a fix to catch newly surfaced errors
- **Persistent audit log** of every run (error, diagnosis, patch, decision) for reporting

---

## Why this project

Most "AI debugging" demos are a single prompt-response. This one is a genuine multi-agent system: each step is a separate, auditable LLM or deterministic node, wired together with conditional routing, retry limits, sandboxed verification, and a human-in-the-loop safety gate — the same architecture patterns used in production agentic systems, applied to a real, demonstrable problem.