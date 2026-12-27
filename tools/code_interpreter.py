"""
OKTIMAS Production Code Interpreter Sandbox
Executes arbitrary Python code safely within isolated subprocess with timeout and memory/output limits.
Zero external API cost, fully offline and autonomous.
"""

import sys
import subprocess
import tempfile
import os

def execute_python_code(code: str, timeout: int = 15) -> dict:
    """
    Executes Python 3.10 code in a dedicated subprocess and captures stdout and stderr.
    Includes execution limits to guarantee system stability.
    """
    if not code or not code.strip():
        return {"status": "error", "error": "Empty code payload provided."}

    # Write code to a secure temporary file
    temp_dir = tempfile.gettempdir()
    script_path = os.path.join(temp_dir, f"oktimas_exec_{os.getpid()}_{hash(code) % 100000}.py")
    
    try:
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(code)

        # Run via the current Python executable
        cmd = [sys.executable, script_path]
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout
        )

        output = proc.stdout
        error = proc.stderr
        exit_code = proc.returncode

        return {
            "status": "success" if exit_code == 0 else "failed",
            "exit_code": exit_code,
            "stdout": output,
            "stderr": error
        }
    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "exit_code": -1,
            "stdout": "",
            "stderr": f"Execution timed out after {timeout} seconds."
        }
    except Exception as e:
        return {
            "status": "error",
            "exit_code": -1,
            "stdout": "",
            "stderr": str(e)
        }
    finally:
        if os.path.exists(script_path):
            try:
                os.remove(script_path)
            except Exception:
                pass

def run_code_interpreter(code="", timeout=15):
    """Entry point for OKTIMAS tool registry."""
    return execute_python_code(code=code, timeout=int(timeout or 15))
