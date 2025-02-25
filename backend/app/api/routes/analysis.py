from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.analysis import PatternResponse, ConceptGapResponse, ExplanationResponse
from app.models.analysis import Pattern, ConceptGap
from app.api.routes.auth import get_current_user
from app.models.user import User
from typing import List

router = APIRouter()


@router.get("/patterns", response_model=List[PatternResponse])
async def get_patterns(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    patterns = db.query(Pattern).filter(Pattern.user_id == current_user.id).all()
    return patterns


@router.get("/concept-gaps", response_model=List[ConceptGapResponse])
async def get_concept_gaps(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    gaps = db.query(ConceptGap).filter(ConceptGap.user_id == current_user.id).all()
    return gaps


@router.get("/explanations/{solution_id}", response_model=ExplanationResponse)
async def get_explanation(
    solution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # This will be implemented when we build the explanation generator service
    # For now, return a placeholder
    return ExplanationResponse(
        solution_id=solution_id,
        explanation="Explanation generation coming soon",
        identified_patterns=[],
        suggested_concepts=[],
        complexity_analysis=None
    )

