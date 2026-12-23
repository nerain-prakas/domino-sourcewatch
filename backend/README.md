# Domino SourceWatch backend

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

The app initializes and seeds its SQLite database on startup. To initialize it
without running the API, use `python -m app.seed`.

## Test

From the `backend/` directory:

```bash
python -m pytest
```

The API docs are available at `http://127.0.0.1:8000/docs`. Clarification
questions are draft-only and are never sent.
