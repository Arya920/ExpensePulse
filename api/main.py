import hmac
import logging
import os
import sqlite3

from fastapi import APIRouter, Depends, FastAPI, Header, Request
from fastapi.responses import JSONResponse

from api.schemas import ExpenseCreate, ExpenseOut
from api.storage import ExpenseStore

logger = logging.getLogger("expensepulse")


class APIError(Exception):
    def __init__(self, code: str, message: str, status_code: int):
        self.code = code
        self.message = message
        self.status_code = status_code


def raise_api_error(code: str, message: str, status_code: int) -> None:
    raise APIError(code=code, message=message, status_code=status_code)


def verify_bearer_token(authorization: str = Header(default="")) -> None:
    expected = os.getenv("AUTH_TOKEN", "")
    prefix = "Bearer "
    token = authorization[len(prefix):] if authorization.startswith(prefix) else ""
    if not expected or not hmac.compare_digest(token.encode(), expected.encode()):
        raise_api_error("unauthorized", "Missing or invalid bearer token", 401)


def create_app(db_path: str = "expenses.db") -> FastAPI:
    app = FastAPI(title="ExpensePulse")
    store = ExpenseStore(db_path)
    router = APIRouter(prefix="/api/v1")

    @app.exception_handler(APIError)
    async def handle_api_error(_request: Request, exc: APIError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, _exc: Exception):
        logger.exception("unhandled_error")
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "internal_error",
                    "message": "Unexpected server error",
                }
            },
        )

    @router.get("/expenses", response_model=list[ExpenseOut])
    def list_expenses(category: str | None = None):
        if category:
            return store.search_by_category(category)
        return store.list_all()

    @router.post(
        "/expenses",
        response_model=ExpenseOut,
        status_code=201,
        dependencies=[Depends(verify_bearer_token)],
    )
    def create_expense(payload: ExpenseCreate):
        description = payload.description.strip()
        if not description:
            raise_api_error("invalid_description", "description is required", 400)
        if payload.amount <= 0:
            raise_api_error("invalid_amount", "amount must be positive", 400)

        expense = store.add(
            description=description,
            amount=payload.amount,
            category=payload.category.strip() or "general",
        )
        logger.info("expense_created id=%s amount=%s", expense["id"], expense["amount"])
        return expense

    @router.put("/expenses/{expense_id}/category")
    def quick_update_category(expense_id: int, payload: dict):
        try:
            new_category = payload.get("category", "general")
            updated = store.update_category(expense_id, new_category)
            print(f"Updated expense {expense_id} to category {new_category}")
            return updated
        except Exception as exc:
            return JSONResponse(
                status_code=400,
                content={"error": str(exc)},
            )

    @app.get("/expenses/summary")
    def expense_summary():
        conn = sqlite3.connect(db_path)
        try:
            cur = conn.execute("SELECT COUNT(*), COALESCE(SUM(amount), 0) FROM expenses")
            count, total = cur.fetchone()
            return {"count": count, "total_amount": total}
        finally:
            conn.close()

    app.include_router(router)
    return app


app = create_app()