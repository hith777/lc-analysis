from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import List, Optional
import json
from app.db.database import get_db
from app.schemas.solution import SolutionCreate, SolutionResponse, SolutionList
from app.models.solution import Solution, SolutionStatus, Attempt
from app.models.problem import Problem
from app.models.analysis import Pattern, PatternType
from app.api.routes.auth import get_current_user
from app.models.user import User
from app.services.code_executor import CodeExecutor
from app.services.pattern_detector import PatternDetector
from app.services.concept_analyzer import ConceptAnalyzer

router = APIRouter()
code_executor = CodeExecutor()
pattern_detector = PatternDetector()
concept_analyzer = ConceptAnalyzer()


@router.post("/", response_model=SolutionResponse, status_code=201)
async def submit_solution(
    solution: SolutionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        # Verify problem exists
        problem = db.query(Problem).filter(Problem.id == solution.problem_id).first()
        if not problem:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        # Parse test cases if available
        test_cases = None
        if problem.test_cases:
            try:
                test_cases = json.loads(problem.test_cases)
            except json.JSONDecodeError:
                test_cases = None
        
        # Execute the solution
        execution_result = code_executor.execute_solution(solution.code, test_cases)
        
        # Determine status - ensure it's a SolutionStatus enum
        status_value = execution_result.get("status", SolutionStatus.FAILED)
        # Convert to enum if it's a string
        if isinstance(status_value, str):
            try:
                status = SolutionStatus(status_value)
            except ValueError:
                status = SolutionStatus.FAILED
        elif isinstance(status_value, SolutionStatus):
            status = status_value
        else:
            status = SolutionStatus.FAILED
        
        error_message = execution_result.get("error_message")
        
        # Convert execution_result to JSON-serializable format
        # Convert any SolutionStatus enums to their string values
        execution_result_for_storage = {}
        if execution_result:
            for key, value in execution_result.items():
                if isinstance(value, SolutionStatus):
                    execution_result_for_storage[key] = value.value
                else:
                    execution_result_for_storage[key] = value
        
        # Detect patterns if solution failed
        detected_patterns = []
        if status == SolutionStatus.FAILED:
            detected_patterns = pattern_detector.detect_patterns(
                solution.code,
                error_message
            )
            
            # Track patterns in database
            for pattern_info in detected_patterns:
                pattern_type = pattern_info.get("type")
                if pattern_type:
                    existing_pattern = db.query(Pattern).filter(
                        Pattern.user_id == current_user.id,
                        Pattern.pattern_type == pattern_type
                    ).first()
                    
                    if existing_pattern:
                        existing_pattern.frequency += 1
                        existing_pattern.last_detected = func.now()
                    else:
                        new_pattern = Pattern(
                            user_id=current_user.id,
                            pattern_type=pattern_type,
                            frequency=1,
                            description=pattern_info.get("description")
                        )
                        db.add(new_pattern)
        
        # Create solution with execution results
        db_solution = Solution(
            user_id=current_user.id,
            problem_id=solution.problem_id,
            code=solution.code,
            language=solution.language,
            time_spent_seconds=solution.time_spent_seconds,
            status=status,
            execution_result=json.dumps(execution_result_for_storage) if execution_result_for_storage else None,
            error_message=error_message
        )
        db.add(db_solution)
        db.commit()
        db.refresh(db_solution)
        
        # Create attempt record if failed
        if status == SolutionStatus.FAILED:
            # Count existing attempts for this solution
            existing_attempts = db.query(Attempt).filter(Attempt.solution_id == db_solution.id).count()
            attempt = Attempt(
                solution_id=db_solution.id,
                attempt_number=existing_attempts + 1,
                error_message=error_message,
                code_snapshot=solution.code
            )
            db.add(attempt)
        
        # Update concept gaps
        concept_analyzer.update_concept_gaps(db, current_user.id)
        
        db.commit()
        db.refresh(db_solution)
        
        return db_solution
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Rollback database transaction on error
        db.rollback()
        # Log the error
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error submitting solution: {str(e)}", exc_info=True)
        # Return a proper error response
        raise HTTPException(status_code=500, detail=f"Error executing solution: {str(e)}")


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

