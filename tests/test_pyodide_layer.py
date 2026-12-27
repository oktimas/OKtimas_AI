"""Pyodide Layer tests — brain/pyodide_layer.py (Wave 36, MPL-2.0 port)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.pyodide_layer import (
    handle_pyodide_command, tool_pyodide, op_check, op_version, op_ops,
    op_info, op_run, op_packages, op_packages_add, op_fs_write, op_fs_read,
    op_fs_list, op_import, new_state, load_state, save_state, PyodideError,
    _run_python, _safe_builtins,
)


class PyodideLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.pyodide_layer as py
        self._orig_state = py.state_path
        self._orig_audit = py.audit_path
        py.state_path = lambda: Path(self.tmp.name) / "pyodide_state.json"
        py.audit_path = lambda: Path(self.tmp.name) / "pyodide_audit.jsonl"

    def tearDown(self):
        import brain.pyodide_layer as py
        py.state_path = self._orig_state
        py.audit_path = self._orig_audit

    def test_check(self):
        r = op_check()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "pyodide")
        self.assertIn("run", r["ops"])

    def test_version(self):
        r = op_version()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "pyodide")

    def test_ops(self):
        r = op_ops()
        self.assertTrue(r["ok"])
        self.assertIn("math", r["stdlib_packages"])
        self.assertIn("numpy", r["available_packages"])

    def test_info(self):
        state = new_state()
        r = op_info(state)
        self.assertTrue(r["ok"])
        self.assertEqual(r["python"], "3.11.0-oktimas-port")

    def test_run_simple(self):
        state = new_state()
        r = op_run(state, "print('hello')")
        self.assertTrue(r["ok"])
        self.assertIn("hello", r["stdout"])

    def test_run_math(self):
        state = new_state()
        r = op_run(state, "_result = math.sqrt(16)")
        self.assertTrue(r["ok"])
        self.assertEqual(r["result"], 4.0)

    def test_run_error(self):
        state = new_state()
        r = op_run(state, "1/0")
        self.assertTrue(r["ok"])
        self.assertTrue(r["error"])

    def test_run_empty(self):
        state = new_state()
        with self.assertRaises(PyodideError):
            op_run(state, "")

    def test_run_os_blocked(self):
        state = new_state()
        r = op_run(state, "import os")
        # os is set to None in safe_globals, so import fails
        self.assertTrue(r["ok"])
        self.assertTrue(r["error"])

    def test_packages(self):
        state = new_state()
        r = op_packages(state)
        self.assertTrue(r["ok"])
        self.assertTrue(r["count"] > 0)
        self.assertIn("math", r["packages"])
        self.assertIn("numpy", r["packages"])

    def test_packages_add(self):
        state = new_state()
        r = op_packages_add(state, "requests", "2.31.0")
        self.assertTrue(r["ok"])
        self.assertEqual(r["package"], "requests")
        self.assertEqual(r["version"], "2.31.0")

    def test_packages_add_empty(self):
        state = new_state()
        with self.assertRaises(PyodideError):
            op_packages_add(state, "")

    def test_packages_add_default_version(self):
        state = new_state()
        r = op_packages_add(state, "scipy")
        self.assertTrue(r["ok"])
        self.assertEqual(r["version"], "1.0.0")

    def test_fs_write_read(self):
        state = new_state()
        r = op_fs_write(state, "/hello.txt", "world")
        self.assertTrue(r["ok"])
        self.assertEqual(r["size"], 5)
        r2 = op_fs_read(state, "/hello.txt")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["content"], "world")

    def test_fs_read_missing(self):
        state = new_state()
        with self.assertRaises(PyodideError):
            op_fs_read(state, "/nope.txt")

    def test_fs_list(self):
        state = new_state()
        op_fs_write(state, "/a.txt", "1")
        op_fs_write(state, "/b.txt", "2")
        op_fs_write(state, "/sub/c.txt", "3")
        r = op_fs_list(state, "/")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 3)
        self.assertIn("/a.txt", r["files"])

    def test_fs_list_subdir(self):
        state = new_state()
        op_fs_write(state, "/sub/c.txt", "3")
        r = op_fs_list(state, "/sub")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 1)

    def test_import_stdlib(self):
        state = new_state()
        r = op_import(state, "math")
        self.assertTrue(r["ok"])
        self.assertEqual(r["module"], "math")

    def test_import_installed(self):
        state = new_state()
        op_packages_add(state, "requests", "2.31.0")
        r = op_import(state, "requests")
        self.assertTrue(r["ok"])
        self.assertEqual(r["source"], "installed")

    def test_import_missing(self):
        state = new_state()
        with self.assertRaises(PyodideError):
            op_import(state, "nope_module")

    def test_report_stats(self):
        state = new_state()
        op_packages_add(state, "numpy")
        r = handle_pyodide_command("report")
        self.assertTrue(r["ok"])
        self.assertEqual(r["packages"], 1)
        r = handle_pyodide_command("stats")
        self.assertTrue(r["ok"])

    def test_clean_confirm_gated(self):
        r = handle_pyodide_command("clean")
        self.assertFalse(r["ok"])
        r = handle_pyodide_command("clean", confirm="yes")
        self.assertTrue(r["ok"])

    def test_state_persist(self):
        import brain.pyodide_layer as py
        s = py.new_state()
        py.save_state(s)
        s2 = py.load_state()
        self.assertEqual(s2["version"], 1)

    def test_safe_builtins(self):
        bl = _safe_builtins()
        self.assertIn("print", bl)
        self.assertIn("len", bl)
        self.assertNotIn("open", bl)
        self.assertNotIn("eval", bl)


class PyodideDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.pyodide_layer as py
        self._orig_state = py.state_path
        self._orig_audit = py.audit_path
        py.state_path = lambda: Path(self.tmp.name) / "pyodide_state.json"
        py.audit_path = lambda: Path(self.tmp.name) / "pyodide_audit.jsonl"

    def tearDown(self):
        import brain.pyodide_layer as py
        py.state_path = self._orig_state
        py.audit_path = self._orig_audit

    def test_tool_pyodide_run(self):
        out = tool_pyodide(op="run", code="print(2+3)")
        self.assertIn("5", out)

    def test_tool_pyodide_packages(self):
        out = tool_pyodide(op="packages")
        self.assertIn("math", out)

    def test_tool_pyodide_fs(self):
        tool_pyodide(op="fs_write", path="/x.txt", content="y")
        out = tool_pyodide(op="fs_read", path="/x.txt")
        self.assertIn("y", out)

    def test_tool_pyodide_import(self):
        out = tool_pyodide(op="import", module="json")
        self.assertIn("json", out)

    def test_tool_pyodide_unknown_op(self):
        out = tool_pyodide(op="bogus")
        self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
