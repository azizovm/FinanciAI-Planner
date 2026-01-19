# AI Financial Planner

FastAPI-based demo app that combines a basic financial-planning backend (SQLite + SQLAlchemy) with an LLM-powered “advisor” layer and a simple HTML/JS frontend.

## Requirements

- Windows/macOS/Linux
- Python **3.12** (recommended). Newer Python versions can break some dependencies.

## Quickstart (Windows PowerShell)

```powershell
cd C:\Users\meziz\PycharmProjects\ai-financial-planner

# Create venv
py -3.12 -m venv .venv312

# Install deps
& .\.venv312\Scripts\python.exe -m pip install -r requirements.txt

# Initialize DB (creates app.db)
& .\.venv312\Scripts\python.exe .\init_db.py

# Run API + UI
& .\.venv312\Scripts\python.exe -m uvicorn src.main:app --reload --port 8001
```

Then open:

- UI: `http://127.0.0.1:8001/`
- API docs: `http://127.0.0.1:8001/docs`

## Optional: spaCy model for better anonymization

The app can run without a spaCy language model installed (it will still anonymize emails/phones). If you want PERSON-name masking, install the small English model:

```powershell
& .\.venv312\Scripts\python.exe -m spacy download en_core_web_sm
```

## Environment variables (optional)

- `OPENAI_API_KEY`: enables real OpenAI calls (otherwise the app uses mock/fallback behavior).
- `SECRET_KEY`: JWT signing key (a dev fallback is used if unset).
- `ENCRYPTION_KEY`: Fernet key for encrypting stored secrets (a dev fallback is used if unset).

## Development-only debugging

If you want JSON tracebacks for unhandled server exceptions, run with:

```powershell
$env:DEBUG_ERRORS = "1"
& .\.venv312\Scripts\python.exe -m uvicorn src.main:app --reload --port 8001
```
