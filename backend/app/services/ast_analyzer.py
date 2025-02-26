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
        
        # Check for DFS pattern (recursive calls, stack usage)
        if self._has_dfs_pattern(analysis):
            return "dfs"
        
        # Check for BFS pattern (queue usage, iterative with queue)
        if self._has_bfs_pattern(analysis):
            return "bfs"
        
        # Check for DP pattern (memoization, bottom-up iteration)
        if self._has_dp_pattern(analysis):
            return "dp"
        
        # Check for greedy pattern (sorting + iteration)
        if self._has_greedy_pattern(analysis):
            return "greedy"
        
        return None
    
    def _has_dfs_pattern(self, analysis: Dict) -> bool:
        """Check if code uses DFS pattern"""
        # Look for recursive function calls or stack usage
        functions = analysis.get("functions", [])
        for func in functions:
            if func.get("is_recursive", False):
                return True
        return "stack" in str(analysis.get("data_structures", set())).lower()
    
    def _has_bfs_pattern(self, analysis: Dict) -> bool:
        """Check if code uses BFS pattern"""
        data_structures = analysis.get("data_structures", set())
        return "queue" in str(data_structures).lower() or "deque" in str(data_structures).lower()
    
    def _has_dp_pattern(self, analysis: Dict) -> bool:
        """Check if code uses DP pattern"""
        # Look for memoization patterns or 2D arrays
        code_lower = str(analysis).lower()
        return "memo" in code_lower or "cache" in code_lower
    
    def _has_greedy_pattern(self, analysis: Dict) -> bool:
        """Check if code uses greedy pattern"""
        # Look for sorting followed by iteration
        imports = analysis.get("imports", [])
        has_sort = any("sort" in str(imp).lower() for imp in imports)
        return has_sort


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
        self.control_flow.append("for_loop")
        self.generic_visit(node)
    
    def visit_While(self, node):
        """Visit while loops"""
        self.control_flow.append("while_loop")
        self.generic_visit(node)
    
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

