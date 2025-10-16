from pydantic import BaseModel
from datetime import date
from typing import Optional

class EmployeeSchema(BaseModel):
    id: Optional[int] = None
    name: str
    salary: float
    salary_date: date

    class Config:
        orm_mode = True
