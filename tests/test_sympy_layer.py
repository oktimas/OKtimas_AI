"""SymPy Layer tests — brain/sympy_layer.py (Wave 31, BSD-3-Clause port)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.sympy_layer import (
    handle_sympy_command, tool_sympy, op_check, op_version, op_ops,
    op_simplify, op_expand, op_factor, op_diff, op_integrate, op_solve,
    op_substitute, op_eval, new_state, load_state, save_state,
    _safe_eval, _tokenize_vars, _parse_assignments, SymPyError,
)


class SymPyLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # point state + audit to temp
        import brain.sympy_layer as sy
        self._orig_state = sy.state_path
        self._orig_audit = sy.audit_path
        sy.state_path = lambda: Path(self.tmp.name) / "sympy_state.json"
        sy.audit_path = lambda: Path(self.tmp.name) / "sympy_audit.jsonl"

    def tearDown(self):
        import brain.sympy_layer as sy
        sy.state_path = self._orig_state
        sy.audit_path = self._orig_audit

    def test_check(self):
        r = op_check()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "sympy")
        self.assertIn("simplify", r["ops"])

    def test_version(self):
        r = op_version()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "sympy")

    def test_ops(self):
        r = op_ops()
        self.assertTrue(r["ok"])
        self.assertIn("diff", r["ops"])
        self.assertIn("solve", r["ops"])

    def test_simplify_number(self):
        r = op_simplify("2 + 3 * 4")
        self.assertTrue(r["ok"])
        self.assertEqual(r["result"], "14")

    def test_expand_binomial(self):
        r = op_expand("(x + y)**2")
        self.assertTrue(r["ok"])
        self.assertIn("x^2", r["result"])
        self.assertIn("y^2", r["result"])

    def test_factor_difference_of_squares(self):
        r = op_factor("x**2 - y**2")
        self.assertTrue(r["ok"])
        self.assertEqual(r["result"], "(x-y)(x+y)")

    def test_diff_power(self):
        r = op_diff("3*x**2", "x")
        self.assertTrue(r["ok"])
        self.assertIn("6*x", r["result"])

    def test_diff_linear(self):
        r = op_diff("5*x", "x")
        self.assertTrue(r["ok"])
        self.assertEqual(r["result"], "5")

    def test_diff_constant(self):
        r = op_diff("7", "x")
        self.assertTrue(r["ok"])
        self.assertEqual(r["result"], "0")

    def test_integrate_power(self):
        r = op_integrate("2*x**2", "x")
        self.assertTrue(r["ok"])
        self.assertIn("2/3*x^3", r["result"])

    def test_integrate_constant(self):
        r = op_integrate("5", "x")
        self.assertTrue(r["ok"])
        self.assertEqual(r["result"], "5*x + C")

    def test_solve_linear(self):
        r = op_solve("2*x = 10", "x")
        self.assertTrue(r["ok"])
        self.assertIn("5.0", r["solutions"])

    def test_solve_quadratic(self):
        r = op_solve("x**2 - 5*x + 6 = 0", "x")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["solutions"]), 2)
        self.assertIn("3.0", r["solutions"])
        self.assertIn("2.0", r["solutions"])

    def test_solve_quadratic_equal_roots(self):
        r = op_solve("x**2 - 2*x + 1 = 0", "x")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["solutions"]), 1)
        self.assertIn("1.0", r["solutions"])

    def test_solve_no_real_roots(self):
        r = op_solve("x**2 + 1 = 0", "x")
        self.assertTrue(r["ok"])
        self.assertEqual(r["solutions"], ["no real roots"])

    def test_substitute(self):
        r = op_substitute("2*x + y", "x=3,y=4")
        self.assertTrue(r["ok"])
        self.assertEqual(r["result"], "10.0")

    def test_eval(self):
        r = op_eval("x**2 + 2*x + 1", "x=3")
        self.assertTrue(r["ok"])
        self.assertEqual(r["result"], "16.0")

    def test_tool_sympy_wrapper(self):
        out = tool_sympy(op="check")
        self.assertIn("SymPy", out)
        self.assertIn("check", out)

    def test_tool_sympy_diff(self):
        out = tool_sympy(op="diff", expr="4*x**3", var="x")
        self.assertIn("12*x^2", out)

    def test_tool_sympy_unknown_op(self):
        out = tool_sympy(op="bogus")
        self.assertIn("❌", out)

    def test_safe_eval(self):
        self.assertAlmostEqual(_safe_eval("2 + 3", {}), 5.0)
        self.assertAlmostEqual(_safe_eval("sin(0)", {}), 0.0)
        self.assertAlmostEqual(_safe_eval("pi", {}), 3.141592653589793)
        with self.assertRaises(SymPyError):
            _safe_eval("__import__('os')", {})

    def test_tokenize_vars(self):
        vars_ = _tokenize_vars("x + y + sin(z)")
        self.assertIn("x", vars_)
        self.assertIn("y", vars_)
        self.assertNotIn("sin", vars_)

    def test_parse_assignments(self):
        env = _parse_assignments("x=2,y=3.5")
        self.assertEqual(env, {"x": 2.0, "y": 3.5})
        with self.assertRaises(SymPyError):
            _parse_assignments("badtoken")

    def test_dispatcher_unknown_op(self):
        r = handle_sympy_command("bogus")
        self.assertFalse(r["ok"])
        self.assertIn("unknown op", r["error"])

    def test_state_persist(self):
        import brain.sympy_layer as sy
        s = sy.new_state()
        sy.save_state(s)
        s2 = sy.load_state()
        self.assertEqual(s2["version"], 1)

    def test_report_stats(self):
        r = handle_sympy_command("report")
        self.assertTrue(r["ok"])
        r = handle_sympy_command("stats")
        self.assertTrue(r["ok"])

    def test_clean_confirm_gated(self):
        r = handle_sympy_command("clean")
        self.assertFalse(r["ok"])
        r = handle_sympy_command("clean", confirm="yes")
        self.assertTrue(r["ok"])


class SymPyDispatcherTests(unittest.TestCase):
    def test_tool_sympy_simplify(self):
        out = tool_sympy(op="simplify", expr="2 + 3 * 4")
        self.assertIn("14", out)

    def test_tool_sympy_factor(self):
        out = tool_sympy(op="factor", expr="x**2 - y**2")
        self.assertIn("(x-y)(x+y)", out)

    def test_tool_sympy_solve(self):
        out = tool_sympy(op="solve", eq="x**2 - 5*x + 6 = 0", var="x")
        self.assertIn("3.0", out)
        self.assertIn("2.0", out)


if __name__ == "__main__":
    unittest.main()
