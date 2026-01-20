# AI Financial Planner

FastAPI-based demo app that combines a basic financial-planning backend (SQLite + SQLAlchemy) with an LLM-powered “advisor” layer and a simple HTML/JS frontend.

## Requirements

- Windows/macOS/Linux
- Python **3.12** (recommended). Python **3.14+** is currently known to break some dependencies (notably spaCy / Pydantic v1 compatibility).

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
& .\.venv312\Scripts\python.exe -m uvicorn src.main:app --reload --port 8001 --app-dir .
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
& .\.venv312\Scripts\python.exe -m uvicorn src.main:app --reload --port 8001 --app-dir .
```

## Troubleshooting

### `ModuleNotFoundError: No module named 'src'`

This almost always means Uvicorn is being started from the wrong working directory.

- Make sure you are in the project root (the folder that contains `src/`).
- Prefer running Uvicorn via Python: `python -m uvicorn ...`.
- If you still see it (common on Windows when using `uvicorn` directly), pass `--app-dir .` as shown above.

### Browser shows `ERR_CONNECTION_REFUSED`

That means nothing is listening on that port.

- If you run Uvicorn without `--port`, it defaults to **8000**.
- Start it explicitly on 8001 (recommended): `python -m uvicorn src.main:app --reload --port 8001 --app-dir .`
