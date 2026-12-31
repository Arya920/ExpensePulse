from pydantic import BaseModel


class ExpenseCreate(BaseModel):
    description: str
    amount: float
    category: str = "general"


class ExpenseOut(BaseModel):
    id: int
    description: str
    amount: float
    category: str