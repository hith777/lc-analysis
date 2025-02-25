from pydantic import BaseModel
from typing import List, Optional
from app.models.problem import Difficulty, ConceptType


class ProblemCreate(BaseModel):
    title: str
    description: str
    difficulty: Difficulty
    tags: List[str] = []
    concept_type: ConceptType
    test_cases: Optional[str] = None
    constraints: Optional[str] = None
    examples: Optional[str] = None


class ProblemResponse(BaseModel):
    id: int
    title: str
    description: str
    difficulty: Difficulty
    tags: List[str]
    concept_type: ConceptType
    test_cases: Optional[str] = None
    constraints: Optional[str] = None
    examples: Optional[str] = None

    class Config:
        from_attributes = True


class ProblemList(BaseModel):
    problems: List[ProblemResponse]
    total: int

