"""Concept Analyzer Service - Analyzes user performance per concept and calculates gaps"""
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.models.solution import Solution, SolutionStatus
from app.models.problem import Problem
from app.models.analysis import ConceptGap
from app.models.enums import ConceptType
from app.services.ast_analyzer import ASTAnalyzer


class ConceptAnalyzer:
    """Analyzes user performance across different problem concepts"""
    
    def __init__(self):
        self.ast_analyzer = ASTAnalyzer()
    
    def calculate_concept_gap(
        self,
        db: Session,
        user_id: int,
        concept_type: ConceptType
    ) -> float:
        """
        Calculate gap score for a specific concept (0-1, higher = bigger gap)
        
        Args:
            db: Database session
            user_id: User ID
            concept_type: Concept to analyze
            
        Returns:
            Gap score between 0 and 1
        """
        # Get all solutions for this concept
        solutions = db.query(Solution).join(Problem).filter(
            Solution.user_id == user_id,
            Problem.concept_type == concept_type
        ).all()
        
        if not solutions:
            return 0.5  # Default gap if no solutions
        
        # Calculate metrics
        total_problems = len(solutions)
        solved_count = sum(1 for s in solutions if s.status == SolutionStatus.SOLVED)
        success_rate = solved_count / total_problems if total_problems > 0 else 0
        
        # Calculate average time (normalized)
        avg_time = sum(s.time_spent_seconds for s in solutions) / total_problems
        time_score = min(avg_time / 3600, 1.0)  # Normalize to 1 hour max
        
        # Calculate average attempts
        total_attempts = sum(len(s.attempts) for s in solutions)
        avg_attempts = total_attempts / total_problems if total_problems > 0 else 0
        attempts_score = min(avg_attempts / 5, 1.0)  # Normalize to 5 attempts max
        
        # Calculate gap score (weighted combination)
        # Lower success rate = higher gap
        # Higher time = higher gap
        # More attempts = higher gap
        gap_score = (
            (1 - success_rate) * 0.5 +  # 50% weight on success rate
            time_score * 0.3 +            # 30% weight on time
            attempts_score * 0.2          # 20% weight on attempts
        )
        
        return round(gap_score, 3)
    
    def update_concept_gaps(self, db: Session, user_id: int) -> List[ConceptGap]:
        """
        Update concept gap scores for all concepts for a user
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            List of updated ConceptGap objects
        """
        gaps = []
        
        for concept_type in ConceptType:
            gap_score = self.calculate_concept_gap(db, user_id, concept_type)
            
            # Find or create concept gap
            existing_gap = db.query(ConceptGap).filter(
                ConceptGap.user_id == user_id,
                ConceptGap.concept_type == concept_type
            ).first()
            
            if existing_gap:
                existing_gap.gap_score = gap_score
                gaps.append(existing_gap)
            else:
                new_gap = ConceptGap(
                    user_id=user_id,
                    concept_type=concept_type,
                    gap_score=gap_score
                )
                db.add(new_gap)
                gaps.append(new_gap)
        
        db.commit()
        return gaps
    
    def get_user_performance_by_concept(
        self,
        db: Session,
        user_id: int
    ) -> Dict[ConceptType, Dict]:
        """
        Get detailed performance metrics per concept
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Dictionary mapping concept_type to performance metrics
        """
        performance = {}
        
        for concept_type in ConceptType:
            solutions = db.query(Solution).join(Problem).filter(
                Solution.user_id == user_id,
                Problem.concept_type == concept_type
            ).all()
            
            if not solutions:
                continue
            
            solved = [s for s in solutions if s.status == SolutionStatus.SOLVED]
            failed = [s for s in solutions if s.status == SolutionStatus.FAILED]
            
            total_time = sum(s.time_spent_seconds for s in solutions)
            avg_time = total_time / len(solutions) if solutions else 0
            
            total_attempts = sum(len(s.attempts) for s in solutions)
            avg_attempts = total_attempts / len(solutions) if solutions else 0
            
            performance[concept_type] = {
                "total_problems": len(solutions),
                "solved": len(solved),
                "failed": len(failed),
                "success_rate": len(solved) / len(solutions) if solutions else 0,
                "avg_time_seconds": round(avg_time, 2),
                "avg_attempts": round(avg_attempts, 2),
                "gap_score": self.calculate_concept_gap(db, user_id, concept_type)
            }
        
        return performance
    
    def detect_concept_from_code(self, code: str, problem_concept: Optional[ConceptType] = None) -> Optional[ConceptType]:
        """
        Detect concept type from code analysis
        
        Args:
            code: Python source code
            problem_concept: Known concept from problem (for validation)
            
        Returns:
            Detected concept type or None
        """
        # Use AST analyzer to detect algorithm pattern
        pattern = self.ast_analyzer.detect_algorithm_pattern(code)
        
        if not pattern:
            return problem_concept  # Fall back to problem's concept
        
        # Map algorithm patterns to concept types
        pattern_to_concept = {
            "dfs": ConceptType.GRAPH,
            "bfs": ConceptType.GRAPH,
            "dp": ConceptType.DYNAMIC_PROGRAMMING,
            "greedy": ConceptType.GREEDY,
            "binary_search": ConceptType.BINARY_SEARCH,
            "two_pointers": ConceptType.TWO_POINTERS,
            "sliding_window": ConceptType.SLIDING_WINDOW
        }
        
        detected = pattern_to_concept.get(pattern)
        
        # If detected concept matches problem concept, return it
        # Otherwise, return detected concept (might indicate user used different approach)
        if detected:
            return detected
        
        return problem_concept

