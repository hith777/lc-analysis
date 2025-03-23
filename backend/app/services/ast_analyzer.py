"""AST Analyzer Service - Parses Python code and extracts structural information"""
import ast
from typing import Dict, List, Any, Optional


class ASTAnalyzer:
    """Analyzes Python code using AST parsing to extract code structure and patterns"""
    
    def __init__(self):
        self.visitor = CodeStructureVisitor()
    
    def analyze(self, code: str) -> Dict[str, Any]:
        """
        Analyze Python code and return structural information
        
        Args:
            code: Python source code as string
            
        Returns:
            Dictionary containing:
            - functions: List of function definitions
            - classes: List of class definitions
            - imports: List of imports
            - data_structures: Set of data structures used
            - control_flow: List of control flow constructs
            - complexity: Basic complexity metrics
        """
        try:
            tree = ast.parse(code)
            self.visitor.visit(tree)
            return self.visitor.get_results()
        except SyntaxError as e:
            return {
                "error": f"Syntax error: {str(e)}",
                "line": e.lineno,
                "functions": [],
                "classes": [],
                "imports": [],
                "data_structures": set(),
                "control_flow": [],
                "complexity": {}
            }
    
    def detect_algorithm_pattern(self, code: str) -> Optional[str]:
        """
        Detect common algorithm patterns in the code
        
        Returns:
            Algorithm pattern name (e.g., 'dfs', 'bfs', 'dp', 'greedy') or None
        """
        analysis = self.analyze(code)
        code_lower = code.lower()
        
        # Check for DFS pattern (recursive calls, stack usage)
        if self._has_dfs_pattern(analysis, code_lower):
            return "dfs"
        
        # Check for BFS pattern (queue usage, iterative with queue)
        if self._has_bfs_pattern(analysis, code_lower):
            return "bfs"
        
        # Check for DP pattern (memoization, bottom-up iteration)
        if self._has_dp_pattern(analysis, code_lower):
            return "dp"
        
        # Check for greedy pattern (sorting + iteration)
        if self._has_greedy_pattern(analysis, code_lower):
            return "greedy"
        
        # Check for binary search pattern
        if self._has_binary_search_pattern(analysis, code_lower):
            return "binary_search"
        
        # Check for two pointers pattern
        if self._has_two_pointers_pattern(analysis, code_lower):
            return "two_pointers"
        
        # Check for sliding window pattern
        if self._has_sliding_window_pattern(analysis, code_lower):
            return "sliding_window"
        
        return None
    
    def calculate_complexity(self, code: str) -> Dict[str, str]:
        """
        Calculate time and space complexity of the code
        
        Returns:
            Dictionary with 'time' and 'space' complexity estimates
        """
        analysis = self.analyze(code)
        if "error" in analysis:
            return {"time": "unknown", "space": "unknown"}
        
        time_complexity = self._estimate_time_complexity(analysis)
        space_complexity = self._estimate_space_complexity(analysis)
        
        return {
            "time": time_complexity,
            "space": space_complexity
        }
    
    def _has_dfs_pattern(self, analysis: Dict, code_lower: str) -> bool:
        """Check if code uses DFS pattern"""
        # Look for recursive function calls or stack usage
        functions = analysis.get("functions", [])
        for func in functions:
            if func.get("is_recursive", False):
                return True
        return "stack" in str(analysis.get("data_structures", set())).lower() or "dfs" in code_lower
    
    def _has_bfs_pattern(self, analysis: Dict, code_lower: str) -> bool:
        """Check if code uses BFS pattern"""
        data_structures = str(analysis.get("data_structures", set())).lower()
        return ("queue" in data_structures or "deque" in data_structures or 
                "collections.deque" in code_lower or "bfs" in code_lower)
    
    def _has_dp_pattern(self, analysis: Dict, code_lower: str) -> bool:
        """Check if code uses DP pattern"""
        # Look for memoization patterns, 2D arrays, or DP keywords
        return ("memo" in code_lower or "cache" in code_lower or 
                "dp" in code_lower or "dynamic" in code_lower)
    
    def _has_greedy_pattern(self, analysis: Dict, code_lower: str) -> bool:
        """Check if code uses greedy pattern"""
        # Look for sorting followed by iteration
        imports = str(analysis.get("imports", [])).lower()
        has_sort = "sort" in imports or "sorted" in code_lower
        return has_sort and "greedy" not in code_lower  # Avoid false positives
    
    def _has_binary_search_pattern(self, analysis: Dict, code_lower: str) -> bool:
        """Check if code uses binary search pattern"""
        return ("binary" in code_lower and "search" in code_lower) or \
               ("bisect" in code_lower) or \
               ("left" in code_lower and "right" in code_lower and 
                "mid" in code_lower and "//" in code_lower)
    
    def _has_two_pointers_pattern(self, analysis: Dict, code_lower: str) -> bool:
        """Check if code uses two pointers pattern"""
        # Look for two pointer variables and pointer movement
        return ("left" in code_lower and "right" in code_lower) or \
               (("i" in code_lower and "j" in code_lower and "pointer" in code_lower) or 
                "two" in code_lower)
    
    def _has_sliding_window_pattern(self, analysis: Dict, code_lower: str) -> bool:
        """Check if code uses sliding window pattern"""
        return ("window" in code_lower or "sliding" in code_lower) or \
               ("left" in code_lower and "right" in code_lower and 
                "while" in str(analysis.get("control_flow", [])).lower())
    
    def _estimate_time_complexity(self, analysis: Dict) -> str:
        """Estimate time complexity based on code structure"""
        control_flow = analysis.get("control_flow", [])
        complexity_info = analysis.get("complexity", {})
        
        # Get actual maximum nesting depth
        max_depth = complexity_info.get("max_depth", 0)
        
        # Count only actual loops (for_loop, while_loop), not if statements
        loops = [cf for cf in control_flow if "loop" in cf.lower()]
        loop_count = len(loops)
        
        # Check for hash map/dict usage which typically means O(n) with single loop
        data_structures = analysis.get("data_structures", [])
        has_dict = "dict" in data_structures or "set" in data_structures
        
        # Use max_depth to better estimate complexity
        # max_depth of 1 = single loop, 2 = nested loops, etc.
        
        # Single loop (max_depth == 1) with hash map is O(n)
        if loop_count == 1 and has_dict and max_depth <= 1:
            return "O(n)"
        # Single loop without hash map
        elif loop_count == 1 and max_depth <= 1:
            return "O(n)"
        # Nested loops - use max_depth to determine complexity
        elif max_depth >= 3:
            return "O(n³) or worse"
        elif max_depth == 2:
            return "O(n²)"
        # Multiple loops but same depth (sequential, not nested)
        elif loop_count > 1 and max_depth <= 1:
            # Sequential loops are still O(n) if each is O(n)
            return "O(n)"
        elif loop_count >= 3:
            return "O(n³) or worse"
        elif loop_count == 2:
            return "O(n²)"
        elif len(control_flow) > 0:
            # Has control flow but no loops - likely O(1) or O(n) for recursion
            return "O(n)"
        else:
            return "O(1)"
    
    def _estimate_space_complexity(self, analysis: Dict) -> str:
        """Estimate space complexity based on data structures"""
        data_structures = analysis.get("data_structures", [])
        ds_count = len(data_structures)
        
        if ds_count > 2:
            return "O(n) or more"
        elif ds_count > 0:
            return "O(n)"
        else:
            return "O(1)"


class CodeStructureVisitor(ast.NodeVisitor):
    """AST visitor to extract code structure"""
    
    def __init__(self):
        self.functions = []
        self.classes = []
        self.imports = []
        self.data_structures = set()
        self.control_flow = []
        self.complexity = {
            "max_depth": 0,
            "total_nodes": 0
        }
        self._current_depth = 0
    
    def visit_FunctionDef(self, node):
        """Visit function definitions"""
        self.functions.append({
            "name": node.name,
            "line": node.lineno,
            "args": [arg.arg for arg in node.args.args],
            "is_recursive": False  # Will be determined later
        })
        self.generic_visit(node)
    
    def visit_ClassDef(self, node):
        """Visit class definitions"""
        self.classes.append({
            "name": node.name,
            "line": node.lineno
        })
        self.generic_visit(node)
    
    def visit_Import(self, node):
        """Visit import statements"""
        for alias in node.names:
            self.imports.append(alias.name)
        self.generic_visit(node)
    
    def visit_ImportFrom(self, node):
        """Visit from ... import statements"""
        module = node.module or ""
        for alias in node.names:
            self.imports.append(f"{module}.{alias.name}")
        self.generic_visit(node)
    
    def visit_List(self, node):
        """Visit list literals"""
        self.data_structures.add("list")
        self.generic_visit(node)
    
    def visit_Dict(self, node):
        """Visit dictionary literals"""
        self.data_structures.add("dict")
        self.generic_visit(node)
    
    def visit_Set(self, node):
        """Visit set literals"""
        self.data_structures.add("set")
        self.generic_visit(node)
    
    def visit_For(self, node):
        """Visit for loops"""
        # Track nesting depth for better complexity analysis
        old_depth = self._current_depth
        self._current_depth += 1
        self.complexity["max_depth"] = max(self.complexity["max_depth"], self._current_depth)
        
        # Add loop with depth info
        self.control_flow.append(f"for_loop_depth_{self._current_depth}")
        self.generic_visit(node)
        
        # Restore depth after visiting children
        self._current_depth = old_depth
    
    def visit_While(self, node):
        """Visit while loops"""
        # Track nesting depth for better complexity analysis
        old_depth = self._current_depth
        self._current_depth += 1
        self.complexity["max_depth"] = max(self.complexity["max_depth"], self._current_depth)
        
        # Add loop with depth info
        self.control_flow.append(f"while_loop_depth_{self._current_depth}")
        self.generic_visit(node)
        
        # Restore depth after visiting children
        self._current_depth = old_depth
    
    def visit_If(self, node):
        """Visit if statements"""
        self.control_flow.append("if_statement")
        self.generic_visit(node)
    
    def get_results(self) -> Dict[str, Any]:
        """Get collected analysis results"""
        return {
            "functions": self.functions,
            "classes": self.classes,
            "imports": self.imports,
            "data_structures": list(self.data_structures),
            "control_flow": self.control_flow,
            "complexity": {
                "function_count": len(self.functions),
                "class_count": len(self.classes),
                "control_flow_count": len(self.control_flow)
            }
        }

