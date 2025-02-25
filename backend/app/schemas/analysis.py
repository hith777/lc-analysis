from pydantic import BaseModel
from typing import List
from datetime import datetime
from app.models.analysis import ConceptType, PatternType


class PatternResponse(BaseModel):
    id: int
    pattern_type: PatternType
    frequency: int
    first_detected: datetime
    last_detected: datetime
    description: str | None = None

    class Config:
        from_attributes = True


class ConceptGapResponse(BaseModel):
    id: int
    concept_type: ConceptType
    gap_score: float
    detected_at: datetime
    last_updated: datetime | None = None

    class Config:
        from_attributes = True


class ExplanationResponse(BaseModel):
    solution_id: int
    explanation: str
    identified_patterns: List[str]
    suggested_concepts: List[str]
    complexity_analysis: dict | None = None

