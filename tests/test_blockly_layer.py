"""Blockly Layer tests — brain/blockly_layer.py (Wave 34, Apache-2.0 port)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.blockly_layer import (
    handle_blockly_command, tool_blockly, op_check, op_version, op_ops,
    op_workspace_new, op_workspace_show, op_workspace_list, op_block_add,
    op_block_list, op_block_show, op_field_add, op_connect, op_disconnect,
    op_toolbox, op_generate, op_validate, op_export, op_import,
    new_state, load_state, save_state, BlocklyError,
    _gen_python, _gen_js, _gen_lua, _gen_dart, _gen_php,
)


class BlocklyLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.blockly_layer as bl
        self._orig_state = bl.state_path
        self._orig_audit = bl.audit_path
        bl.state_path = lambda: Path(self.tmp.name) / "blockly_state.json"
        bl.audit_path = lambda: Path(self.tmp.name) / "blockly_audit.jsonl"

    def tearDown(self):
        import brain.blockly_layer as bl
        bl.state_path = self._orig_state
        bl.audit_path = self._orig_audit

    def test_check(self):
        r = op_check()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "blockly")
        self.assertIn("generate", r["ops"])

    def test_version(self):
        r = op_version()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "blockly")

    def test_ops(self):
        r = op_ops()
        self.assertTrue(r["ok"])
        self.assertIn("controls_if", r["block_types"])
        self.assertIn("python", r["languages"])
        self.assertIn("javascript", r["languages"])

    def test_workspace_new(self):
        state = new_state()
        r = op_workspace_new(state, "ws1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["workspace"], "ws1")

    def test_workspace_new_duplicate(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        with self.assertRaises(BlocklyError):
            op_workspace_new(state, "ws1")

    def test_workspace_new_empty(self):
        state = new_state()
        with self.assertRaises(BlocklyError):
            op_workspace_new(state, "")

    def test_workspace_show(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        r = op_workspace_show(state, "ws1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["workspace"], "ws1")

    def test_workspace_show_missing(self):
        state = new_state()
        with self.assertRaises(BlocklyError):
            op_workspace_show(state, "nope")

    def test_workspace_list(self):
        state = new_state()
        op_workspace_new(state, "a")
        op_workspace_new(state, "b")
        r = op_workspace_list(state)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertIn("a", r["workspaces"])
        self.assertIn("b", r["workspaces"])

    def test_block_add(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        r = op_block_add(state, "ws1", "math_number", "b1",
                         fields_json='{"NUM": "x", "value": "5"}')
        self.assertTrue(r["ok"])
        self.assertEqual(r["block"], "b1")
        self.assertEqual(r["type"], "math_number")

    def test_block_add_auto_id(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        r = op_block_add(state, "ws1", "text", "")
        self.assertTrue(r["ok"])
        self.assertIsNotNone(r["block"])

    def test_block_add_bad_type(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        with self.assertRaises(BlocklyError):
            op_block_add(state, "ws1", "dragon_block", "b1")

    def test_block_list(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "math_number", "b1")
        op_block_add(state, "ws1", "text", "b2")
        r = op_block_list(state, "ws1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)

    def test_block_show(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "math_number", "b1")
        r = op_block_show(state, "ws1", "b1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["block"]["id"], "b1")

    def test_block_show_missing(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        with self.assertRaises(BlocklyError):
            op_block_show(state, "ws1", "nope")

    def test_field_add(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "math_number", "b1")
        r = op_field_add(state, "ws1", "b1", "NUM", "y")
        self.assertTrue(r["ok"])
        self.assertEqual(r["field"], {"NUM": "y"})

    def test_connect(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "controls_repeat", "p1")
        op_block_add(state, "ws1", "text_print", "c1")
        r = op_connect(state, "ws1", "p1", "c1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["connection"]["parent"], "p1")
        self.assertEqual(r["connection"]["child"], "c1")

    def test_connect_bad_parent(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        with self.assertRaises(BlocklyError):
            op_connect(state, "ws1", "nope", "c1")

    def test_disconnect(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "controls_repeat", "p1")
        op_block_add(state, "ws1", "text_print", "c1")
        op_connect(state, "ws1", "p1", "c1")
        r = op_disconnect(state, "ws1", "c1")
        self.assertTrue(r["ok"])

    def test_toolbox_logic(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        r = op_toolbox(state, "ws1", "logic")
        self.assertTrue(r["ok"])
        self.assertIn("controls_if", r["blocks"])

    def test_toolbox_all(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        r = op_toolbox(state, "ws1", "all")
        self.assertTrue(r["ok"])
        self.assertTrue(r["count"] > 0)

    def test_gen_python(self):
        blocks = [{"id": "b1", "type": "math_number",
                   "fields": {"NUM": "x", "value": "5"}}]
        code = _gen_python(blocks)
        self.assertIn("x = 5", code)

    def test_gen_js(self):
        blocks = [{"id": "b1", "type": "text_print",
                   "fields": {"TEXT": '"hello"'}}]
        code = _gen_js(blocks)
        self.assertIn("console.log", code)

    def test_gen_lua(self):
        blocks = [{"id": "b1", "type": "controls_repeat",
                   "fields": {"TIMES": "3"}}]
        code = _gen_lua(blocks)
        self.assertIn("for i = 1, 3 do", code)

    def test_gen_dart(self):
        blocks = [{"id": "b1", "type": "controls_if",
                   "fields": {"IF0": "x > 0"}}]
        code = _gen_dart(blocks)
        self.assertIn("if (x > 0) {", code)

    def test_gen_php(self):
        blocks = [{"id": "b1", "type": "math_number",
                   "fields": {"NUM": "x", "value": "10"}}]
        code = _gen_php(blocks)
        self.assertIn("$x = 10;", code)

    def test_generate_python(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "math_number", "b1",
                     fields_json='{"NUM": "x", "value": "5"}')
        r = op_generate(state, "ws1", "python")
        self.assertTrue(r["ok"])
        self.assertEqual(r["language"], "python")
        self.assertIn("x = 5", r["code"])

    def test_generate_js(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "text_print", "b1",
                     fields_json='{"TEXT": "hello"}')
        r = op_generate(state, "ws1", "javascript")
        self.assertTrue(r["ok"])
        self.assertEqual(r["language"], "javascript")

    def test_validate(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "logic_compare", "b1")
        r = op_validate(state, "ws1")
        self.assertTrue(r["ok"])
        self.assertIn("warnings", r)

    def test_export(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        op_block_add(state, "ws1", "math_number", "b1")
        r = op_export(state, "ws1")
        self.assertTrue(r["ok"])
        self.assertIn("json", r)

    def test_import(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        payload = json.dumps({"blocks": [{"id": "b1", "type": "text",
                                          "fields": {}}]})
        r = op_import(state, "ws1", payload)
        self.assertTrue(r["ok"])
        self.assertEqual(r["blocks_imported"], 1)

    def test_report_stats(self):
        state = new_state()
        op_workspace_new(state, "ws1")
        r = handle_blockly_command("report")
        self.assertTrue(r["ok"])
        r = handle_blockly_command("stats")
        self.assertTrue(r["ok"])

    def test_clean_confirm_gated(self):
        r = handle_blockly_command("clean")
        self.assertFalse(r["ok"])
        r = handle_blockly_command("clean", confirm="yes")
        self.assertTrue(r["ok"])

    def test_state_persist(self):
        import brain.blockly_layer as bl
        s = bl.new_state()
        bl.save_state(s)
        s2 = bl.load_state()
        self.assertEqual(s2["version"], 1)


class BlocklyDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.blockly_layer as bl
        self._orig_state = bl.state_path
        self._orig_audit = bl.audit_path
        bl.state_path = lambda: Path(self.tmp.name) / "blockly_state.json"
        bl.audit_path = lambda: Path(self.tmp.name) / "blockly_audit.jsonl"

    def tearDown(self):
        import brain.blockly_layer as bl
        bl.state_path = self._orig_state
        bl.audit_path = self._orig_audit

    def test_tool_blockly_workspace_new(self):
        out = tool_blockly(op="workspace_new", name="demo")
        self.assertIn("demo", out)

    def test_tool_blockly_block_add(self):
        tool_blockly(op="workspace_new", name="demo")
        out = tool_blockly(op="block_add", ws="demo", type="math_number",
                           id="b1", fields_json='{"NUM": "x", "value": "7"}')
        self.assertIn("b1", out)

    def test_tool_blockly_generate(self):
        tool_blockly(op="workspace_new", name="demo")
        tool_blockly(op="block_add", ws="demo", type="text_print",
                     id="b2", fields_json='{"TEXT": "hi"}')
        out = tool_blockly(op="generate", ws="demo", lang="python")
        self.assertIn("print", out)

    def test_tool_blockly_unknown_op(self):
        out = tool_blockly(op="bogus")
        self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
