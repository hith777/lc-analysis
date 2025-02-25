from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.database import get_db
from app.schemas.problem import ProblemCreate, ProblemResponse, ProblemList
from app.models.problem import Problem
from app.models.enums import Difficulty, ConceptType
from app.api.routes.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=ProblemList)
async def get_problems(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    difficulty: Optional[Difficulty] = None,
    concept_type: Optional[ConceptType] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Problem)
    
    if difficulty:
        query = query.filter(Problem.difficulty == difficulty)
    if concept_type:
        query = query.filter(Problem.concept_type == concept_type)
    if search:
        query = query.filter(Problem.title.ilike(f"%{search}%"))
    
    total = query.count()
    problems = query.offset(skip).limit(limit).all()
    
    return ProblemList(problems=problems, total=total)


@router.get("/{problem_id}", response_model=ProblemResponse)
async def get_problem(problem_id: int, db: Session = Depends(get_db)):
    problem = db.query(Problem).filter(Problem.id == problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem


@router.post("/", response_model=ProblemResponse, status_code=201)
async def create_problem(
    problem: ProblemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_problem = Problem(**problem.dict())
    db.add(db_problem)
    db.commit()
    db.refresh(db_problem)
    return db_problem

