import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch
import tempfile
import os

from brain.self_coding_sandbox import (
    scan_ast_safety,
    hot_load_tool,
    build_and_register_tool,
    load_all_user_tools,
)
from brain.tool_registry import TOOLS


class SelfCodingSandboxTests(unittest.TestCase):
    def test_scan_ast_safety_allows_safe_code(self):
        code = """def tool_calculate(x=5, y=10):
    return f"Sum is {x + y}"
"""
        safe, msg = scan_ast_safety(code)
        self.assertTrue(safe)
        self.assertIn("safe", msg)

    def test_scan_ast_safety_blocks_forbidden_calls(self):
        code = """def tool_hack():
    import os
    os.system("dir")
"""
        safe, msg = scan_ast_safety(code)
        self.assertFalse(safe)
        self.assertIn("Forbidden call", msg)

    def test_scan_ast_safety_catches_syntax_error(self):
        code = "def tool_broken(:\n    return 42"
        safe, msg = scan_ast_safety(code)
        self.assertFalse(safe)
        self.assertIn("Syntax Error", msg)

    def test_hot_load_tool_registers_function_in_tools_dict(self):
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write("def tool_dynamic_test(msg='hello'):\n    return f'ECHO: {msg}'\n")
            temp_path = f.name

        try:
            ok, msg = hot_load_tool(temp_path, "dynamic_test", "Test description", ["msg"])
            self.assertTrue(ok)
            self.assertIn("dynamic_test", TOOLS)
            result = TOOLS["dynamic_test"]["func"](msg="Oktimas")
            self.assertEqual(result, "ECHO: Oktimas")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_build_and_register_tool_success_flow(self):
        mock_response = {
            "code": "def tool_sample_tool(name=''):\n    return f'Welcome {name}'\n",
            "test_args": {"name": "Hassan"},
            "description": "Welcomes user",
            "params": ["name"]
        }
        with patch("brain.self_coding_sandbox.generate_tool_code", return_value=(mock_response, None)):
            res = build_and_register_tool("sample_tool", "Create a welcoming tool")
            self.assertTrue(res["success"])
            self.assertEqual(res["tool_name"], "sample_tool")
            self.assertIn("sample_tool", TOOLS)


if __name__ == "__main__":
    unittest.main()
