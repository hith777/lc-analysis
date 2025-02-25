from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.models.solution import SolutionStatus


class SolutionCreate(BaseModel):
    problem_id: int
    code: str
    language: str = "python"
    time_spent_seconds: float


class SolutionResponse(BaseModel):
    id: int
    user_id: int
    problem_id: int
    code: str
    language: str
    submitted_at: datetime
    time_spent_seconds: float
    status: SolutionStatus
    execution_result: Optional[str] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class SolutionList(BaseModel):
    solutions: List[SolutionResponse]
    total: int

