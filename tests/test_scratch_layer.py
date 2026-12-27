"""Scratch Layer tests — brain/scratch_layer.py (Wave 33, BSD-3-Clause port)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.scratch_layer import (
    handle_scratch_command, tool_scratch, op_check, op_version, op_ops,
    op_stage_new, op_stage_show, op_stage_backdrop, op_sprite_add,
    op_sprite_list, op_sprite_show, op_script_add, op_script_list,
    op_run, op_broadcast, op_green_flag, op_key_press, op_click_sprite,
    new_state, load_state, save_state, ScratchError, _eval_expr,
    _run_script,
)


class ScratchLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.scratch_layer as sc
        self._orig_state = sc.state_path
        self._orig_audit = sc.audit_path
        sc.state_path = lambda: Path(self.tmp.name) / "scratch_state.json"
        sc.audit_path = lambda: Path(self.tmp.name) / "scratch_audit.jsonl"

    def tearDown(self):
        import brain.scratch_layer as sc
        sc.state_path = self._orig_state
        sc.audit_path = self._orig_audit

    def test_check(self):
        r = op_check()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "scratch")
        self.assertIn("run", r["ops"])

    def test_version(self):
        r = op_version()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "scratch")

    def test_ops(self):
        r = op_ops()
        self.assertTrue(r["ok"])
        self.assertIn("move", r["motion"])
        self.assertIn("say", r["looks"])
        self.assertIn("wait", r["control"])

    def test_stage_new(self):
        state = new_state()
        r = op_stage_new(state)
        self.assertTrue(r["ok"])
        self.assertIn("backdrop", r["stage"])

    def test_stage_backdrop(self):
        state = new_state()
        op_stage_new(state)
        r = op_stage_backdrop(state, "blue sky")
        self.assertTrue(r["ok"])
        self.assertEqual(r["stage"]["backdrop"], "blue sky")

    def test_sprite_add(self):
        state = new_state()
        r = op_sprite_add(state, "cat", "cat-costume")
        self.assertTrue(r["ok"])
        self.assertEqual(r["sprite"], "cat")
        self.assertEqual(r["costume"], "cat-costume")

    def test_sprite_add_duplicate(self):
        state = new_state()
        op_sprite_add(state, "cat")
        with self.assertRaises(ScratchError):
            op_sprite_add(state, "cat")

    def test_sprite_add_empty_name(self):
        state = new_state()
        with self.assertRaises(ScratchError):
            op_sprite_add(state, "")

    def test_sprite_list(self):
        state = new_state()
        op_sprite_add(state, "cat")
        op_sprite_add(state, "dog")
        r = op_sprite_list(state)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertIn("cat", r["sprites"])
        self.assertIn("dog", r["sprites"])

    def test_sprite_show(self):
        state = new_state()
        op_sprite_add(state, "cat")
        r = op_sprite_show(state, "cat")
        self.assertTrue(r["ok"])
        self.assertEqual(r["sprite"]["name"], "cat")

    def test_sprite_show_missing(self):
        state = new_state()
        with self.assertRaises(ScratchError):
            op_sprite_show(state, "nope")

    def test_eval_expr_number(self):
        self.assertEqual(_eval_expr(5, {}), 5.0)
        self.assertEqual(_eval_expr("7", {}), 7.0)

    def test_eval_expr_add(self):
        expr = {"op": "add", "args": [3, 4]}
        self.assertEqual(_eval_expr(expr, {}), 7.0)

    def test_eval_expr_join(self):
        expr = {"op": "join", "args": ["Hello ", "World"]}
        self.assertEqual(_eval_expr(expr, {}), "Hello World")

    def test_eval_expr_pick_random(self):
        expr = {"op": "pick_random", "args": [1, 10]}
        val = _eval_expr(expr, {})
        self.assertTrue(1.0 <= val <= 10.0)

    def test_script_add(self):
        state = new_state()
        op_sprite_add(state, "cat")
        blocks = [{"type": "move", "args": {"steps": 10}}]
        r = op_script_add(state, "cat", json.dumps(blocks))
        self.assertTrue(r["ok"])
        self.assertEqual(r["blocks_added"], 1)

    def test_script_add_bad_json(self):
        state = new_state()
        with self.assertRaises(ScratchError):
            op_script_add(state, "cat", "not json")

    def test_script_list(self):
        state = new_state()
        op_sprite_add(state, "cat")
        op_script_add(state, "cat",
                      '[{"type": "move", "args": {"steps": 10}}]')
        r = op_script_list(state, "cat")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 1)
        self.assertEqual(r["blocks"][0]["type"], "move")

    def test_run_move(self):
        state = new_state()
        op_sprite_add(state, "cat")
        op_script_add(state, "cat",
                      '[{"type": "move", "args": {"steps": 10}}]')
        r = op_run(state, "cat", steps="10")
        self.assertTrue(r["ok"])
        self.assertEqual(r["executed"], 1)
        self.assertIn("move 10.0", r["log"][0])

    def test_run_turn(self):
        state = new_state()
        op_sprite_add(state, "cat")
        op_script_add(state, "cat",
                      '[{"type": "turn", "args": {"degrees": 90}}]')
        r = op_run(state, "cat", steps="10")
        self.assertTrue(r["ok"])
        self.assertIn("turn 90.0", r["log"][0])

    def test_run_say(self):
        state = new_state()
        op_sprite_add(state, "cat")
        op_script_add(state, "cat",
                      '[{"type": "say", "args": {"message": "hi", "seconds": 2}}]')
        r = op_run(state, "cat", steps="10")
        self.assertTrue(r["ok"])
        self.assertIn("say", r["log"][0])

    def test_run_repeat(self):
        state = new_state()
        op_sprite_add(state, "cat")
        blocks = [{
            "type": "repeat",
            "args": {"times": 3,
                     "blocks": [{"type": "move", "args": {"steps": 1}}]},
        }]
        op_script_add(state, "cat", json.dumps(blocks))
        r = op_run(state, "cat", steps="100")
        self.assertTrue(r["ok"])
        self.assertEqual(r["executed"], 3)

    def test_run_if_else_true(self):
        state = new_state()
        op_sprite_add(state, "cat")
        blocks = [{
            "type": "if_else",
            "args": {"condition": True,
                     "if_true": [{"type": "say",
                                  "args": {"message": "yes"}}],
                     "if_false": [{"type": "say",
                                   "args": {"message": "no"}}]},
        }]
        op_script_add(state, "cat", json.dumps(blocks))
        r = op_run(state, "cat", steps="100")
        self.assertTrue(r["ok"])
        self.assertIn("yes", r["log"][0])

    def test_run_if_else_false(self):
        state = new_state()
        op_sprite_add(state, "cat")
        blocks = [{
            "type": "if_else",
            "args": {"condition": False,
                     "if_true": [{"type": "say",
                                  "args": {"message": "yes"}}],
                     "if_false": [{"type": "say",
                                   "args": {"message": "no"}}]},
        }]
        op_script_add(state, "cat", json.dumps(blocks))
        r = op_run(state, "cat", steps="100")
        self.assertTrue(r["ok"])
        self.assertIn("no", r["log"][0])

    def test_broadcast(self):
        state = new_state()
        r = op_broadcast(state, "start game")
        self.assertTrue(r["ok"])
        self.assertEqual(r["message"], "start game")

    def test_green_flag(self):
        state = new_state()
        op_sprite_add(state, "cat")
        blocks = [{"type": "when_green_flag",
                   "args": {},
                   "blocks": [{"type": "say",
                               "args": {"message": "hello"}}]}]
        op_script_add(state, "cat", json.dumps(blocks))
        r = op_green_flag(state)
        self.assertTrue(r["ok"])
        self.assertIn("hello", r["log"][0])

    def test_key_press(self):
        state = new_state()
        op_sprite_add(state, "cat")
        blocks = [{"type": "when_key",
                   "args": {"key": "space"},
                   "blocks": [{"type": "move",
                               "args": {"steps": 5}}]}]
        op_script_add(state, "cat", json.dumps(blocks))
        r = op_key_press(state, "space")
        self.assertTrue(r["ok"])
        self.assertIn("move 5.0", r["log"][0])

    def test_key_press_wrong_key(self):
        state = new_state()
        op_sprite_add(state, "cat")
        blocks = [{"type": "when_key",
                   "args": {"key": "space"},
                   "blocks": [{"type": "move",
                               "args": {"steps": 5}}]}]
        op_script_add(state, "cat", json.dumps(blocks))
        r = op_key_press(state, "enter")
        self.assertTrue(r["ok"])
        self.assertEqual(r["executed"], 0)

    def test_click_sprite(self):
        state = new_state()
        op_sprite_add(state, "cat")
        blocks = [{"type": "when_clicked",
                   "args": {},
                   "blocks": [{"type": "say",
                               "args": {"message": "clicked"}}]}]
        op_script_add(state, "cat", json.dumps(blocks))
        r = op_click_sprite(state, "cat")
        self.assertTrue(r["ok"])
        self.assertIn("clicked", r["log"][0])

    def test_report_stats(self):
        state = new_state()
        op_sprite_add(state, "cat")
        r = handle_scratch_command("report")
        self.assertTrue(r["ok"])
        r = handle_scratch_command("stats")
        self.assertTrue(r["ok"])

    def test_clean_confirm_gated(self):
        r = handle_scratch_command("clean")
        self.assertFalse(r["ok"])
        r = handle_scratch_command("clean", confirm="yes")
        self.assertTrue(r["ok"])

    def test_state_persist(self):
        import brain.scratch_layer as sc
        s = sc.new_state()
        sc.save_state(s)
        s2 = sc.load_state()
        self.assertEqual(s2["version"], 1)


class ScratchDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.scratch_layer as sc
        self._orig_state = sc.state_path
        self._orig_audit = sc.audit_path
        sc.state_path = lambda: Path(self.tmp.name) / "scratch_state.json"
        sc.audit_path = lambda: Path(self.tmp.name) / "scratch_audit.jsonl"

    def tearDown(self):
        import brain.scratch_layer as sc
        sc.state_path = self._orig_state
        sc.audit_path = self._orig_audit

    def test_tool_scratch_sprite_add(self):
        out = tool_scratch(op="sprite_add", name="bear")
        self.assertIn("bear", out)

    def test_tool_scratch_run(self):
        tool_scratch(op="sprite_add", name="bear")
        tool_scratch(op="script_add", target="bear",
                     block_json='[{"type": "move", "args": {"steps": 10}}]')
        out = tool_scratch(op="run", target="bear", steps="10")
        self.assertIn("move", out)

    def test_tool_scratch_unknown_op(self):
        out = tool_scratch(op="bogus")
        self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
