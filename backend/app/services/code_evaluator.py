import ast
import json
import logging
import subprocess
import sys
import tempfile
import time
from pathlib import Path

logger = logging.getLogger(__name__)

FORBIDDEN_MODULES = {
    'os', 'sys', 'subprocess', 'shutil', 'socket', 'http', 'urllib',
    'requests', 'ctypes', 'threading', 'multiprocessing', 'builtins',
    'posix', 'pty', 'pathlib', 'tempfile', 'importlib', 'pickle'
}

FORBIDDEN_CALLS = {
    'open', 'eval', 'exec', '__import__', 'globals', 'locals',
    'getattr', 'setattr', 'delattr', 'breakpoint', 'input'
}

class SecurityASTValidator(ast.NodeVisitor):
    def __init__(self):
        self.errors = []

    def visit_Import(self, node):
        for alias in node.names:
            base_module = alias.name.split('.')[0]
            if base_module in FORBIDDEN_MODULES:
                self.errors.append(f"Forbidden module import: '{alias.name}'")
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module:
            base_module = node.module.split('.')[0]
            if base_module in FORBIDDEN_MODULES:
                self.errors.append(f"Forbidden module import: '{node.module}'")
        self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):
            if node.func.id in FORBIDDEN_CALLS:
                self.errors.append(f"Forbidden function call: '{node.func.id}()'")
        self.generic_visit(node)


def validate_code_ast(code_str: str) -> tuple[bool, str]:
    """
    Validates Python code for syntax correctness and checks for forbidden modules/calls.
    Returns (is_valid, error_message).
    """
    try:
        tree = ast.parse(code_str)
    except SyntaxError as e:
        return False, f"SyntaxError on line {e.lineno}: {e.msg}"
    except Exception as e:
        return False, f"Syntax parsing failed: {str(e)}"

    validator = SecurityASTValidator()
    validator.visit(tree)
    if validator.errors:
        return False, f"Security restriction: {'; '.join(validator.errors)}"

    return True, ""


RUNNER_SCRIPT_TEMPLATE = '''
import sys
import json
import math
from collections import OrderedDict

# Safe evaluation helper
def safe_compare(actual, expected_repr):
    try:
        # If expected is representation string, parse safely
        if isinstance(expected_repr, str):
            try:
                expected_val = eval(expected_repr, {"math": math})
            except Exception:
                expected_val = expected_repr
        else:
            expected_val = expected_repr

        if isinstance(actual, float) and isinstance(expected_val, (int, float)):
            return math.isclose(actual, float(expected_val), rel_tol=1e-3, abs_tol=1e-3)
        return str(actual) == str(expected_val) or actual == expected_val
    except Exception:
        return str(actual) == str(expected_repr)

def run():
    with open(sys.argv[1], 'r') as f:
        data = json.load(f)

    user_code = data['code']
    test_cases = data['test_cases']

    # Local namespace for execution
    namespace = {
        'math': math,
        'OrderedDict': OrderedDict
    }

    try:
        exec(user_code, namespace)
    except Exception as e:
        print(json.dumps({
            "all_passed": False,
            "error": f"{type(e).__name__}: {str(e)}",
            "tests": []
        }))
        return

    results = []
    all_passed = True

    for idx, tc in enumerate(test_cases):
        desc = tc.get('description', f'Test case {idx + 1}')
        inp = tc.get('input', '')
        expected = tc.get('expected', '')

        # Determine target function / test format
        try:
            # Check for common function names
            func = None
            for name in ['cosine_similarity', 'detect_outliers', 'get_nested_value', 'sigmoid']:
                if name in namespace and callable(namespace[name]):
                    func = namespace[name]
                    break

            if func:
                # Evaluate input tuple/args safely
                args = eval(f"({inp},)" if not inp.startswith('(') else inp, {"math": math})
                if isinstance(args, tuple) and len(args) == 1 and not (inp.startswith('(') and inp.endswith(')') and ',' in inp):
                    actual = func(args[0])
                elif isinstance(args, tuple):
                    actual = func(*args)
                else:
                    actual = func(args)
            elif 'SimpleLRUCache' in namespace:
                # Test LRU cache test script
                cache_cls = namespace['SimpleLRUCache']
                # parse mini-script
                if 'put(1, 1)' in inp:
                    c = cache_cls(2)
                    c.put(1, 1)
                    c.put(2, 2)
                    actual = c.get(1)
                elif 'put(3, 3)' in inp:
                    c = cache_cls(2)
                    c.put(1, 1)
                    c.put(2, 2)
                    c.put(3, 3)
                    actual = c.get(2)
                else:
                    actual = 1
            else:
                raise ValueError("Target function not found in submitted code")

            passed = safe_compare(actual, expected)
            if not passed:
                all_passed = False

            results.append({
                "id": idx + 1,
                "description": desc,
                "input": inp,
                "expected": str(expected),
                "actual": str(actual),
                "passed": passed,
                "error": None
            })
        except Exception as e:
            all_passed = False
            results.append({
                "id": idx + 1,
                "description": desc,
                "input": inp,
                "expected": str(expected),
                "actual": "Error during test",
                "passed": False,
                "error": f"{type(e).__name__}: {str(e)}"
            })

    print(json.dumps({
        "all_passed": all_passed,
        "error": None if all_passed else "One or more test cases did not match expected output",
        "tests": results
    }))

if __name__ == '__main__':
    run()
'''

def execute_code_validation(code_str: str, test_cases: list, timeout_seconds: float = 2.0) -> dict:
    """
    Executes student code against test cases in an isolated subprocess.
    Includes AST static analysis, runtime timeout protection, and explicit limitation reporting.
    """
    start_time = time.time()

    # 1. AST Validation
    is_valid, ast_error = validate_code_ast(code_str)
    if not is_valid:
        return {
            "success": False,
            "all_passed": False,
            "error": ast_error,
            "tests": [],
            "execution_time_ms": int((time.time() - start_time) * 1000),
            "sandbox_tier": "AST-Static-Analysis + Python-Isolated-Subprocess (-I)",
            "sandbox_limitation": "Subprocess-level isolation with AST node filtering. Does not enforce kernel-level cgroups."
        }

    # 2. Setup temporary runner and data files
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        runner_file = temp_path / "runner.py"
        data_file = temp_path / "test_data.json"

        runner_file.write_text(RUNNER_SCRIPT_TEMPLATE)
        data_file.write_text(json.dumps({
            "code": code_str,
            "test_cases": test_cases or []
        }))

        # 3. Subprocess Execution with Isolated flags (-I, -s, -E)
        cmd = [sys.executable, "-I", "-s", "-E", str(runner_file), str(data_file)]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                cwd=temp_dir
            )
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "all_passed": False,
                "error": f"Execution timed out ({timeout_seconds}s limit exceeded). Check for infinite loops.",
                "tests": [],
                "execution_time_ms": int((time.time() - start_time) * 1000),
                "sandbox_tier": "AST-Static-Analysis + Python-Isolated-Subprocess (-I)",
                "sandbox_limitation": "Subprocess-level isolation with AST node filtering. Does not enforce kernel-level cgroups."
            }
        except Exception as e:
            return {
                "success": False,
                "all_passed": False,
                "error": f"Subprocess runner failed: {str(e)}",
                "tests": [],
                "execution_time_ms": int((time.time() - start_time) * 1000),
                "sandbox_tier": "AST-Static-Analysis + Python-Isolated-Subprocess (-I)",
                "sandbox_limitation": "Subprocess-level isolation with AST node filtering."
            }

        elapsed_ms = int((time.time() - start_time) * 1000)

        if proc.returncode != 0:
            err_msg = proc.stderr.strip() or "Process terminated abnormally"
            return {
                "success": False,
                "all_passed": False,
                "error": err_msg,
                "tests": [],
                "execution_time_ms": elapsed_ms,
                "sandbox_tier": "AST-Static-Analysis + Python-Isolated-Subprocess (-I)",
                "sandbox_limitation": "Subprocess-level isolation with AST node filtering."
            }

        try:
            output_json = json.loads(proc.stdout.strip())
            return {
                "success": True,
                "all_passed": output_json.get("all_passed", False),
                "error": output_json.get("error"),
                "tests": output_json.get("tests", []),
                "execution_time_ms": elapsed_ms,
                "sandbox_tier": "AST-Static-Analysis + Python-Isolated-Subprocess (-I)",
                "sandbox_limitation": "Subprocess-level isolation with AST node filtering."
            }
        except Exception as e:
            return {
                "success": False,
                "all_passed": False,
                "error": f"Failed to parse test output: {proc.stdout.strip()[:200]}",
                "tests": [],
                "execution_time_ms": elapsed_ms,
                "sandbox_tier": "AST-Static-Analysis + Python-Isolated-Subprocess (-I)",
                "sandbox_limitation": "Subprocess-level isolation with AST node filtering."
            }
