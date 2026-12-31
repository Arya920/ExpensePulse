# ExpensePulse

Small expense tracker: a FastAPI JSON API and a Streamlit dashboard. Team standards are defined in `RULES.yaml`.

## Structure
- `api/main.py`: FastAPI app factory `create_app()`. Defines `/api/v1` routes, `verify_bearer_token`
  (checks `Authorization: Bearer <token>` against the `AUTH_TOKEN` env var), and
  `raise_api_error(code, message, status_code)` (the only way to return an error).
- `api/schemas.py`: Pydantic request/response models (`ExpenseCreate`, `ExpenseOut`).
- `api/storage.py`: `ExpenseStore`, the only module that talks to SQLite.
- `ui/dashboard.py`: Streamlit UI. Calls the API over HTTP with `requests`.
- `tests/test_expenses.py`: pytest suite using FastAPI's `TestClient`.

## Conventions
- API routes live under `/api/v1/`.
- Logging uses the `expensepulse` logger from Python's `logging` module.
- Configuration and secrets come from environment variables.
- The UI never imports `api` code.
- Error responses follow `{"error": {"code": ..., "message": ...}}`.

## Run
    pip install -r requirements.txt
    set AUTH_TOKEN=choose-any-value
    uvicorn api.main:app --port 8000
    streamlit run ui/dashboard.py
    pytest