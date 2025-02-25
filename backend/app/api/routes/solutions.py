from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.database import get_db
from app.schemas.solution import SolutionCreate, SolutionResponse, SolutionList
from app.models.solution import Solution, SolutionStatus
from app.models.problem import Problem
from app.api.routes.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=SolutionResponse, status_code=201)
async def submit_solution(
    solution: SolutionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify problem exists
    problem = db.query(Problem).filter(Problem.id == solution.problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    
    # Create solution (status will be determined by execution later)
    db_solution = Solution(
        user_id=current_user.id,
        problem_id=solution.problem_id,
        code=solution.code,
        language=solution.language,
        time_spent_seconds=solution.time_spent_seconds,
        status=SolutionStatus.FAILED  # Default, will be updated after analysis
    )
    db.add(db_solution)
    db.commit()
    db.refresh(db_solution)
    return db_solution


@router.get("/", response_model=SolutionList)
async def get_solutions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    problem_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Solution).filter(Solution.user_id == current_user.id)
    
    if problem_id:
        query = query.filter(Solution.problem_id == problem_id)
    
    total = query.count()
    solutions = query.order_by(Solution.submitted_at.desc()).offset(skip).limit(limit).all()
    
    return SolutionList(solutions=solutions, total=total)


@router.get("/{solution_id}", response_model=SolutionResponse)
async def get_solution(
    solution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    solution = db.query(Solution).filter(
        Solution.id == solution_id,
        Solution.user_id == current_user.id
    ).first()
    if not solution:
        raise HTTPException(status_code=404, detail="Solution not found")
    return solution

