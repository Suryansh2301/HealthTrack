# HealthTrack

Patients log symptoms (description + severity 1–10); the app lists them in a table and charts the 30-day average severity.

## Setup & run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest                                        # run tests
uvicorn app.main:create_app --factory --reload   # http://127.0.0.1:8000
```

## API
| Method | Path | Notes |
|---|---|---|
| POST | `/api/symptoms` | `{patient_id, description, severity, timestamp?}` → 201 + message; 422 on invalid input |
| GET | `/api/patients/{id}/symptoms` | all logs, ascending by timestamp |
| GET | `/api/patients/{id}/trend?days=30` | daily average severity |

## Key decisions
- **FastAPI + SQLite (stdlib `sqlite3`)**: zero setup, parameterised queries (no SQL injection), DB-level CHECK constraints as a second line of defence behind Pydantic validation.
- **Layers**: `schemas.py` (validation) → `main.py` (HTTP) → `repository.py` (SQL), so each is testable alone.
- **Timestamps** stored as fixed-width UTC ISO strings so sorting is chronological; ties broken by `id`.
- **Frontend** uses `textContent` (no XSS), shows network/server/validation errors, Chart.js for the trend.
- **TDD**: tests in `tests/` were written before the implementation (repository, API and edge cases).

## AI usage
_Fill in honestly: tools used (e.g. Claude), which parts they touched (tests, README), HTML and I verify the DB and schemas, Error handling, some test cases, API routing, input data validation, and also checked the logs in sorted order.
