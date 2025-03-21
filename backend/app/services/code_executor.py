"""Code Executor Service - Safely executes Python code and tests solutions"""
import subprocess
import sys
import json
import tempfile
import os
from typing import Dict, List, Optional, Any
from app.models.solution import SolutionStatus


class CodeExecutor:
    """Safely executes Python code and validates against test cases"""
    
    def __init__(self, timeout: int = 5):
        """
        Initialize code executor
        
        Args:
            timeout: Execution timeout in seconds (default: 5)
        """
        self.timeout = timeout
    
    def execute_solution(
        self,
        code: str,
        test_cases: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Execute Python code and test against test cases
        
        Args:
            code: Python source code
            test_cases: List of test cases with input and expected output
            
        Returns:
            Dictionary with execution results:
            - status: 'solved', 'failed', or 'error'
            - passed: Number of test cases passed
            - total: Total number of test cases
            - results: Detailed results per test case
            - error_message: Error message if execution failed
            - execution_time: Time taken to execute
        """
        # First validate syntax before attempting to run tests
        syntax_check = self._validate_syntax(code)
        if not syntax_check.get("syntax_valid", False):
            return syntax_check
        
        if not test_cases:
            # If no test cases, just check if code is syntactically valid
            return syntax_check
        
        # Create a temporary file for the code
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            # Execute the code with test cases
            result = self._run_tests(temp_file, test_cases)
            return result
        except Exception as e:
            return {
                "status": SolutionStatus.FAILED,
                "passed": 0,
                "total": len(test_cases) if test_cases else 0,
                "results": [],
                "error_message": f"Execution error: {str(e)}",
                "execution_time": 0
            }
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def _validate_syntax(self, code: str) -> Dict[str, Any]:
        """Validate Python code syntax"""
        try:
            compile(code, '<string>', 'exec')
            return {
                "status": SolutionStatus.SOLVED,
                "passed": 0,
                "total": 0,
                "results": [],
                "error_message": None,
                "execution_time": 0,
                "syntax_valid": True
            }
        except SyntaxError as e:
            # Provide more detailed syntax error information
            error_line = e.lineno or 0
            error_text = e.text or ""
            error_offset = e.offset or 0
            
            error_msg = f"Syntax error at line {error_line}: {e.msg}"
            if error_text:
                error_msg += f"\nLine {error_line}: {error_text.rstrip()}"
                if error_offset:
                    error_msg += f"\n{' ' * (error_offset - 1)}^"
            
            return {
                "status": SolutionStatus.FAILED,
                "passed": 0,
                "total": 0,
                "results": [],
                "error_message": error_msg,
                "execution_time": 0,
                "syntax_valid": False
            }
        except Exception as e:
            return {
                "status": SolutionStatus.FAILED,
                "passed": 0,
                "total": 0,
                "results": [],
                "error_message": f"Error validating syntax: {str(e)}",
                "execution_time": 0,
                "syntax_valid": False
            }
    
    def _run_tests(self, code_file: str, test_cases: List[Dict]) -> Dict[str, Any]:
        """Run test cases against the code"""
        import time
        
        # Create test runner script
        test_runner = self._create_test_runner(code_file, test_cases)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(test_runner)
            test_file = f.name
        
        try:
            start_time = time.time()
            
            # Execute test runner
            result = subprocess.run(
                [sys.executable, test_file],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            execution_time = time.time() - start_time
            
            if result.returncode != 0:
                # Execution failed - get full error message
                error_msg = result.stderr or result.stdout
                # Include both stderr and stdout for better debugging
                if result.stderr and result.stdout:
                    error_msg = f"{result.stderr}\n\nSTDOUT:\n{result.stdout}"
                elif result.stdout:
                    error_msg = result.stdout
                
                return {
                    "status": SolutionStatus.FAILED,
                    "passed": 0,
                    "total": len(test_cases),
                    "results": [],
                    "error_message": error_msg[:1000],  # Increased limit for better debugging
                    "execution_time": round(execution_time, 3)
                }
            
            # Parse results
            try:
                results = json.loads(result.stdout)
                passed = sum(1 for r in results if r.get("passed", False))
                
                status = SolutionStatus.SOLVED if passed == len(test_cases) else SolutionStatus.FAILED
                
                return {
                    "status": status,
                    "passed": passed,
                    "total": len(test_cases),
                    "results": results,
                    "error_message": None if status == SolutionStatus.SOLVED else "Some test cases failed",
                    "execution_time": round(execution_time, 3)
                }
            except json.JSONDecodeError:
                return {
                    "status": SolutionStatus.FAILED,
                    "passed": 0,
                    "total": len(test_cases),
                    "results": [],
                    "error_message": "Failed to parse test results",
                    "execution_time": round(execution_time, 3)
                }
        finally:
            if os.path.exists(test_file):
                os.unlink(test_file)
    
    def _create_test_runner(self, code_file: str, test_cases: List[Dict]) -> str:
        """Create a test runner script"""
        test_runner = f"""
import sys
import json
import importlib.util

# Load the solution code
spec = importlib.util.spec_from_file_location("solution", "{code_file}")
solution = importlib.util.module_from_spec(spec)
sys.modules["solution"] = solution
spec.loader.exec_module(solution)

# Get the main function (assuming it's called 'solve' or similar)
# This is a simplified version - in production, you'd need to handle different function names
if hasattr(solution, 'solve'):
    solve_func = solution.solve
elif hasattr(solution, 'solution'):
    solve_func = solution.solution
else:
    # Try to find any function that's not a builtin
    funcs = [getattr(solution, name) for name in dir(solution) 
             if callable(getattr(solution, name)) and not name.startswith('_')]
    solve_func = funcs[0] if funcs else None

if not solve_func:
    print(json.dumps([{{"passed": False, "error": "No solution function found"}}] * {len(test_cases)}))
    sys.exit(1)

# Run test cases
results = []
test_cases = {json.dumps(test_cases)}

for i, test_case in enumerate(test_cases):
    try:
        input_data = test_case.get("input", {{}})
        # Support both "expected" and "output" fields
        expected = test_case.get("expected") or test_case.get("output")
        
        # Call the solution function
        if isinstance(input_data, dict):
            result = solve_func(**input_data)
        elif isinstance(input_data, list):
            result = solve_func(*input_data)
        else:
            result = solve_func(input_data)
        
        # Compare results
        passed = result == expected
        results.append({{
            "test_case": i + 1,
            "passed": passed,
            "input": input_data,
            "expected": expected,
            "actual": result,
            "error": None
        }})
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        results.append({{
            "test_case": i + 1,
            "passed": False,
            "input": test_case.get("input", {{}}),
            "expected": test_case.get("expected") or test_case.get("output"),
            "actual": None,
            "error": str(e),
            "traceback": error_trace
        }})

print(json.dumps(results))
"""
        return test_runner

