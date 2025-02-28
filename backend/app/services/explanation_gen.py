"""Explanation Generator Service - Generates contextual explanations for solutions"""
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.models.solution import Solution
from app.models.problem import Problem
from app.models.enums import ConceptType, PatternType
from app.services.ast_analyzer import ASTAnalyzer
from app.services.pattern_detector import PatternDetector
from app.services.concept_analyzer import ConceptAnalyzer


class ExplanationGenerator:
    """Generates explanations for why solutions failed or took long"""
    
    def __init__(self):
        self.ast_analyzer = ASTAnalyzer()
        self.pattern_detector = PatternDetector()
        self.concept_analyzer = ConceptAnalyzer()
    
    def generate_explanation(
        self,
        db: Session,
        solution: Solution
    ) -> Dict[str, any]:
        """
        Generate explanation for a solution
        
        Args:
            db: Database session
            solution: Solution object
            
        Returns:
            Dictionary with explanation, patterns, and suggestions
        """
        problem = db.query(Problem).filter(Problem.id == solution.problem_id).first()
        if not problem:
            return self._default_explanation()
        
        # Analyze the code
        code_analysis = self.ast_analyzer.analyze(solution.code)
        patterns = self.pattern_detector.detect_patterns(
            solution.code,
            solution.error_message
        )
        
        # Build explanation
        explanation_parts = []
        identified_patterns = []
        suggested_concepts = []
        
        # Check solution status
        if solution.status.value == "failed":
            explanation_parts.append(self._explain_failure(
                solution, problem, patterns, code_analysis
            ))
        elif solution.status.value == "solved":
            explanation_parts.append(self._explain_success(
                solution, problem, code_analysis
            ))
        else:
            explanation_parts.append(self._explain_partial(
                solution, problem, patterns
            ))
        
        # Extract patterns
        for pattern in patterns:
            identified_patterns.append(pattern.get("type").value if hasattr(pattern.get("type"), "value") else str(pattern.get("type")))
        
        # Generate suggestions
        suggestions = self._generate_suggestions(
            solution, problem, patterns, code_analysis
        )
        suggested_concepts = suggestions.get("concepts", [])
        
        # Complexity analysis
        complexity = self.ast_analyzer.calculate_complexity(solution.code)
        
        return {
            "solution_id": solution.id,
            "explanation": " ".join(explanation_parts),
            "identified_patterns": list(set(identified_patterns)),
            "suggested_concepts": suggested_concepts,
            "complexity_analysis": complexity,
            "patterns_detail": patterns
        }
    
    def _explain_failure(
        self,
        solution: Solution,
        problem: Problem,
        patterns: List[Dict],
        code_analysis: Dict
    ) -> str:
        """Generate explanation for failed solution"""
        explanation = f"Your solution for '{problem.title}' didn't pass all test cases. "
        
        # Check for specific error patterns
        if solution.error_message:
            if "IndexError" in solution.error_message:
                explanation += "You encountered an IndexError, which suggests an array indexing issue. "
            elif "TypeError" in solution.error_message:
                explanation += "You encountered a TypeError, indicating a type mismatch. "
            elif "timeout" in solution.error_message.lower():
                explanation += "Your solution timed out, which may indicate an infinite loop or inefficient algorithm. "
        
        # Check for detected patterns
        pattern_types = [p.get("type") for p in patterns if p.get("type")]
        
        if PatternType.OFF_BY_ONE in pattern_types:
            explanation += "A common issue detected: off-by-one error in array indexing. Check your loop boundaries and array access indices. "
        
        if PatternType.INFINITE_LOOP in pattern_types:
            explanation += "Your code may contain an infinite loop. Review your loop termination conditions. "
        
        if PatternType.WRONG_DATA_STRUCTURE in pattern_types:
            explanation += "Consider using a more efficient data structure. For example, use a set for O(1) membership testing instead of a list. "
        
        # Check concept recognition
        detected_concept = self.concept_analyzer.detect_concept_from_code(
            solution.code, problem.concept_type
        )
        
        if detected_concept != problem.concept_type:
            explanation += f"This problem is typically solved using {problem.concept_type.value} approach. "
        
        # Add general advice
        if len(solution.attempts) > 3:
            explanation += f"You've made {len(solution.attempts)} attempts. Consider reviewing the problem constraints and examples more carefully. "
        
        return explanation.strip()
    
    def _explain_success(
        self,
        solution: Solution,
        problem: Problem,
        code_analysis: Dict
    ) -> str:
        """Generate explanation for successful solution"""
        explanation = f"Great job solving '{problem.title}'! "
        
        # Check complexity
        complexity = self.ast_analyzer.calculate_complexity(solution.code)
        time_comp = complexity.get("time", "")
        
        if "n²" in time_comp or "n³" in time_comp:
            explanation += f"Your solution works but has {time_comp} time complexity. "
            explanation += "Consider optimizing it further. "
        else:
            explanation += "Your solution has good time complexity. "
        
        # Check if optimal approach was used
        detected_concept = self.concept_analyzer.detect_concept_from_code(
            solution.code, problem.concept_type
        )
        
        if detected_concept == problem.concept_type:
            explanation += f"You correctly identified this as a {problem.concept_type.value} problem. "
        
        if solution.time_spent_seconds < 1800:  # Less than 30 minutes
            explanation += "You solved it efficiently! "
        
        return explanation.strip()
    
    def _explain_partial(
        self,
        solution: Solution,
        problem: Problem,
        patterns: List[Dict]
    ) -> str:
        """Generate explanation for partial solution"""
        explanation = f"Your solution for '{problem.title}' passed some test cases but not all. "
        explanation += "This suggests your approach is on the right track, but there may be edge cases you haven't considered. "
        
        if PatternType.MISSING_EDGE_CASE in [p.get("type") for p in patterns]:
            explanation += "Pay special attention to edge cases like empty inputs, single elements, or boundary conditions. "
        
        return explanation.strip()
    
    def _generate_suggestions(
        self,
        solution: Solution,
        problem: Problem,
        patterns: List[Dict],
        code_analysis: Dict
    ) -> Dict[str, List[str]]:
        """Generate suggestions for improvement"""
        suggestions = {
            "concepts": [],
            "patterns": [],
            "optimization": []
        }
        
        # Concept suggestions
        if solution.status.value == "failed":
            suggestions["concepts"].append(problem.concept_type.value)
            # Suggest related concepts
            related = self._get_related_concepts(problem.concept_type)
            suggestions["concepts"].extend([c.value for c in related])
        
        # Pattern-based suggestions
        for pattern in patterns:
            pattern_type = pattern.get("type")
            if pattern_type == PatternType.OFF_BY_ONE:
                suggestions["patterns"].append("Review array indexing and loop boundaries")
            elif pattern_type == PatternType.INFINITE_LOOP:
                suggestions["patterns"].append("Check loop termination conditions")
            elif pattern_type == PatternType.WRONG_DATA_STRUCTURE:
                suggestions["patterns"].append("Consider more efficient data structures")
        
        # Optimization suggestions
        complexity = self.ast_analyzer.calculate_complexity(solution.code)
        if "n²" in complexity.get("time", "") or "n³" in complexity.get("time", ""):
            suggestions["optimization"].append("Consider optimizing time complexity")
        
        return suggestions
    
    def _get_related_concepts(self, concept: ConceptType) -> List[ConceptType]:
        """Get related concepts for suggestions"""
        related_map = {
            ConceptType.ARRAY: [ConceptType.TWO_POINTERS, ConceptType.SLIDING_WINDOW],
            ConceptType.GRAPH: [ConceptType.TREE, ConceptType.DYNAMIC_PROGRAMMING],
            ConceptType.DYNAMIC_PROGRAMMING: [ConceptType.GREEDY, ConceptType.BACKTRACKING],
            ConceptType.BINARY_SEARCH: [ConceptType.TWO_POINTERS, ConceptType.ARRAY],
        }
        return related_map.get(concept, [])
    
    def _default_explanation(self) -> Dict:
        """Return default explanation when problem not found"""
        return {
            "solution_id": 0,
            "explanation": "Unable to generate explanation. Problem not found.",
            "identified_patterns": [],
            "suggested_concepts": [],
            "complexity_analysis": None
        }

