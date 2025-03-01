from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.analysis import PatternResponse, ConceptGapResponse, ExplanationResponse
from app.models.analysis import Pattern, ConceptGap
from app.models.solution import Solution
from app.services.concept_analyzer import ConceptAnalyzer
from app.services.explanation_gen import ExplanationGenerator
from app.api.routes.auth import get_current_user
from app.models.user import User
from typing import List

router = APIRouter()
concept_analyzer = ConceptAnalyzer()
explanation_generator = ExplanationGenerator()


@router.get("/patterns", response_model=List[PatternResponse])
async def get_patterns(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all mistake patterns detected for the current user"""
    patterns = db.query(Pattern).filter(
        Pattern.user_id == current_user.id
    ).order_by(Pattern.frequency.desc()).all()
    return patterns


@router.get("/concept-gaps", response_model=List[ConceptGapResponse])
async def get_concept_gaps(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get concept gap analysis for the current user"""
    # Update gaps before returning to ensure latest data
    concept_analyzer.update_concept_gaps(db, current_user.id)
    
    gaps = db.query(ConceptGap).filter(
        ConceptGap.user_id == current_user.id
    ).order_by(ConceptGap.gap_score.desc()).all()
    return gaps


@router.get("/performance")
async def get_performance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get detailed performance metrics per concept"""
    performance = concept_analyzer.get_user_performance_by_concept(db, current_user.id)
    return performance


@router.get("/explanations/{solution_id}", response_model=ExplanationResponse)
async def get_explanation(
    solution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get auto-generated explanation for a solution"""
    # Verify solution belongs to user
    solution = db.query(Solution).filter(
        Solution.id == solution_id,
        Solution.user_id == current_user.id
    ).first()
    
    if not solution:
        raise HTTPException(status_code=404, detail="Solution not found")
    
    # Generate explanation
    explanation_data = explanation_generator.generate_explanation(db, solution)
    
    return ExplanationResponse(
        solution_id=solution_id,
        explanation=explanation_data.get("explanation", ""),
        identified_patterns=explanation_data.get("identified_patterns", []),
        suggested_concepts=explanation_data.get("suggested_concepts", []),
        complexity_analysis=explanation_data.get("complexity_analysis")
    )

