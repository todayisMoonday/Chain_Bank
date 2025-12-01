from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    name: Optional[str]
    age: int
    gender: str
    military: bool
    goal_amount: int
    goal_months: int
    primary_bank: str
    used_banks: str
    job: int
    has_maturity: bool
    savings_purpose: str
