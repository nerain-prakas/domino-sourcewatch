# Domino SourceWatch backend

For the local hackathon app, double-click **Start SourceWatch.cmd** in the repository root. It checks setup and serves both frontend and backend at `http://127.0.0.1:8765`. The instructions below also describe the separate developer workflow.


## Run

From the `backend/` directory, create a Python 3.11 virtual environment, install
the dependencies, and start the API:

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The document API initializes its SQLite tables on first use. Applications, evidence-linked requirements, reviews, comparison history and conditional plans share the same database. Applications start empty; add them in the dashboard.

## Test

From the `backend/` directory:

```bash
python -m pytest
```

The API docs are available at `http://127.0.0.1:8000/docs`. Clarification
questions are draft-only and are never sent.
