"""Pattern Detector Service - Detects common mistakes and error patterns"""
import re
from typing import Dict, List, Optional, Tuple
from app.models.enums import PatternType
from app.services.ast_analyzer import ASTAnalyzer


class PatternDetector:
    """Detects common mistake patterns in code and error messages"""
    
    def __init__(self):
        self.ast_analyzer = ASTAnalyzer()
    
    def detect_patterns(self, code: str, error_message: Optional[str] = None) -> List[Dict]:
        """
        Detect mistake patterns in code and error messages
        
        Args:
            code: Python source code
            error_message: Optional error message from execution
            
        Returns:
            List of detected patterns with type and description
        """
        patterns = []
        
        # Detect patterns from error messages
        if error_message:
            error_patterns = self._detect_from_error(error_message)
            patterns.extend(error_patterns)
        
        # Detect patterns from code structure
        code_patterns = self._detect_from_code(code)
        patterns.extend(code_patterns)
        
        return patterns
    
    def _detect_from_error(self, error_message: str) -> List[Dict]:
        """Detect patterns from error messages"""
        patterns = []
        error_lower = error_message.lower()
        
        # IndexError detection
        if "indexerror" in error_lower or "list index out of range" in error_lower:
            patterns.append({
                "type": PatternType.INDEX_ERROR,
                "description": "Index out of range - accessing array/list element that doesn't exist",
                "confidence": 0.9
            })
        
        # TypeError detection
        if "typeerror" in error_lower:
            patterns.append({
                "type": PatternType.TYPE_ERROR,
                "description": "Type mismatch - operation on incompatible types",
                "confidence": 0.9
            })
        
        # Off-by-one error hints
        if any(phrase in error_lower for phrase in [
            "index out of range", "out of bounds", "boundary"
        ]):
            patterns.append({
                "type": PatternType.OFF_BY_ONE,
                "description": "Possible off-by-one error - check array bounds",
                "confidence": 0.7
            })
        
        # Infinite loop hints
        if "timeout" in error_lower or "exceeded" in error_lower:
            patterns.append({
                "type": PatternType.INFINITE_LOOP,
                "description": "Possible infinite loop - execution timeout",
                "confidence": 0.8
            })
        
        return patterns
    
    def _detect_from_code(self, code: str) -> List[Dict]:
        """Detect patterns from code structure"""
        patterns = []
        
        # Detect off-by-one errors
        off_by_one = self._detect_off_by_one(code)
        if off_by_one:
            patterns.append(off_by_one)
        
        # Detect infinite loops
        infinite_loop = self._detect_infinite_loop(code)
        if infinite_loop:
            patterns.append(infinite_loop)
        
        # Detect wrong data structure usage
        wrong_ds = self._detect_wrong_data_structure(code)
        if wrong_ds:
            patterns.append(wrong_ds)
        
        # Detect missing edge cases
        missing_edge = self._detect_missing_edge_case(code)
        if missing_edge:
            patterns.append(missing_edge)
        
        # Detect complexity issues
        complexity_issue = self._detect_complexity_issue(code)
        if complexity_issue:
            patterns.append(complexity_issue)
        
        return patterns
    
    def _detect_off_by_one(self, code: str) -> Optional[Dict]:
        """Detect potential off-by-one errors"""
        # Common patterns: len() - 1, range(len()), array[i+1]
        patterns = [
            r'\[len\([^)]+\)\]',  # array[len(array)]
            r'range\(len\([^)]+\)\s*\+\s*1\)',  # range(len(arr) + 1)
            r'\[i\s*\+\s*1\].*\[i\]',  # accessing i+1 without bounds check
        ]
        
        for pattern in patterns:
            if re.search(pattern, code):
                return {
                    "type": PatternType.OFF_BY_ONE,
                    "description": "Potential off-by-one error detected in array indexing",
                    "confidence": 0.7,
                    "line_hint": self._find_line_number(code, pattern)
                }
        
        return None
    
    def _detect_infinite_loop(self, code: str) -> Optional[Dict]:
        """Detect potential infinite loops"""
        analysis = self.ast_analyzer.analyze(code)
        
        # Check for while loops without clear termination
        while_loops = [cf for cf in analysis.get("control_flow", []) if "while" in cf.lower()]
        
        if while_loops:
            # Look for while True without break conditions
            if "while true" in code.lower() or "while 1" in code.lower():
                # Check if there's a break statement
                if code.count("break") == 0:
                    return {
                        "type": PatternType.INFINITE_LOOP,
                        "description": "Potential infinite loop - while True without break",
                        "confidence": 0.8
                    }
        
        # Check for loops with no increment
        if "for i in range" in code.lower():
            # Check if i is modified inside loop
            if "i +=" not in code and "i -=" not in code:
                pass  # Normal for loop
        
        return None
    
    def _detect_wrong_data_structure(self, code: str) -> Optional[Dict]:
        """Detect potentially wrong data structure usage"""
        code_lower = code.lower()
        
        # Using list for frequent lookups (should use set/dict)
        if "in " in code and "list" in code_lower:
            # Check if 'in' is used with a list variable
            if re.search(r'\bin\s+\w+\s*:', code) or re.search(r'\w+\s+in\s+\w+\[', code):
                return {
                    "type": PatternType.WRONG_DATA_STRUCTURE,
                    "description": "Using list for membership testing - consider set for O(1) lookup",
                    "confidence": 0.6
                }
        
        # Using list.append in loop when list comprehension would be better
        if code.count("append") > 3 and "for" in code_lower:
            return {
                "type": PatternType.WRONG_DATA_STRUCTURE,
                "description": "Multiple append operations - consider list comprehension",
                "confidence": 0.5
            }
        
        return None
    
    def _detect_missing_edge_case(self, code: str) -> Optional[Dict]:
        """Detect potential missing edge cases"""
        # Check for empty input handling
        if "if len" in code.lower() or "if not" in code.lower():
            # Check if there's early return for empty cases
            if "return" in code.lower():
                return None  # Likely has edge case handling
        
        # Check for null/None handling
        if "none" not in code.lower() and "null" not in code.lower():
            # Might be missing None checks
            if "def " in code.lower():
                return {
                    "type": PatternType.MISSING_EDGE_CASE,
                    "description": "Potential missing edge case handling - check for None/empty inputs",
                    "confidence": 0.5
                }
        
        return None
    
    def _detect_complexity_issue(self, code: str) -> Optional[Dict]:
        """Detect time/space complexity issues"""
        complexity = self.ast_analyzer.calculate_complexity(code)
        
        time_comp = complexity.get("time", "")
        space_comp = complexity.get("space", "")
        
        issues = []
        
        # Check for high time complexity
        if "n³" in time_comp or "worse" in time_comp:
            issues.append({
                "type": PatternType.TIME_COMPLEXITY,
                "description": f"High time complexity detected: {time_comp}",
                "confidence": 0.7
            })
        
        # Check for high space complexity
        if "more" in space_comp:
            issues.append({
                "type": PatternType.SPACE_COMPLEXITY,
                "description": f"High space complexity detected: {space_comp}",
                "confidence": 0.7
            })
        
        return issues[0] if issues else None
    
    def _find_line_number(self, code: str, pattern: str) -> Optional[int]:
        """Find approximate line number where pattern occurs"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            if re.search(pattern, line):
                return i
        return None

