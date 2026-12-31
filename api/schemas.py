from pydantic import BaseModel


class ExpenseCreate(BaseModel):
    description: str
    amount: float
    category: str = "general"


class ExpenseUpdate(BaseModel):
    description: str | None = None
    amount: float | None = None
    category: str | None = None


class ExpenseOut(BaseModel):
    id: int
    description: str
    amount: float
    category: str