# Backend

The `backend/` directory contains the FastAPI runtime for JARVIS.

It is responsible for:

- REST API routes
- local runtime services
- ToolRegistry and governed tool execution
- AuditLog integration
- DiagCenter endpoints
- memory and workspace APIs
- voice, research, documents and operator features

## Start locally

From the repository root:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e .[dev]
jarvis-api
```

Alternative direct start:

```powershell
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

## Health check

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

## Main areas

| Path | Purpose |
|---|---|
| `routes/` | FastAPI route modules |
| `services/` | runtime services and business logic |
| `runtime/` | local runtime helpers and storage adapters if present |
| `main.py` | application entrypoint and router registration |
| `config.py` | backend configuration and paths |

## Safety rules

Backend changes must preserve:

- explicit RiskLevels
- ConfirmationFlow for medium and high-risk actions
- AuditLog events for important actions
- WindowsAllowlist boundaries for local files
- microphone default off
- no secrets committed to the repository

## Tests

```powershell
ruff check .
black --check .
pytest tests/backend
```

For new backend modules, add tests for success paths, failure paths and security boundaries.