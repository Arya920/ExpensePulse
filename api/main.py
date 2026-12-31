import hmac
import logging
import os

from fastapi import APIRouter, Depends, FastAPI, Header, Request
from fastapi.responses import JSONResponse

from api.schemas import ExpenseCreate, ExpenseOut, ExpenseUpdate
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
        cleaned = category.strip() if category else None
        return store.list_all(category=cleaned or None)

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

    @router.patch(
        "/expenses/{expense_id}",
        response_model=ExpenseOut,
        dependencies=[Depends(verify_bearer_token)],
    )
    def update_expense(expense_id: int, payload: ExpenseUpdate):
        existing = store.get_by_id(expense_id)
        if existing is None:
            raise_api_error("not_found", "Expense not found", 404)

        description = (
            payload.description.strip()
            if payload.description is not None
            else existing["description"]
        )
        if not description:
            raise_api_error("invalid_description", "description cannot be blank", 400)

        amount = payload.amount if payload.amount is not None else existing["amount"]
        if amount <= 0:
            raise_api_error("invalid_amount", "amount must be positive", 400)

        category = (
            payload.category.strip() or "general"
            if payload.category is not None
            else existing["category"]
        )

        updated = store.update(
            expense_id=expense_id,
            description=description,
            amount=amount,
            category=category,
        )
        logger.info("expense_updated id=%s amount=%s", expense_id, amount)
        return updated

    app.include_router(router)
    return app


app = create_app()