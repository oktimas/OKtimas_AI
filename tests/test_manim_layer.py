"""Manim Layer tests — brain/manim_layer.py (Wave 32, Apache-2.0 port)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.manim_layer import (
    handle_manim_command, tool_manim, op_check, op_version, op_ops,
    op_scene_new, op_scene_list, op_scene_show, op_mobject_add,
    op_mobject_list, op_anim_add, op_anim_list, op_play, op_render,
    op_wait, op_camera, new_state, load_state, save_state, ManimError,
    _new_mobject, _new_animation,
)


class ManimLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.manim_layer as mm
        self._orig_state = mm.state_path
        self._orig_audit = mm.audit_path
        mm.state_path = lambda: Path(self.tmp.name) / "manim_state.json"
        mm.audit_path = lambda: Path(self.tmp.name) / "manim_audit.jsonl"

    def tearDown(self):
        import brain.manim_layer as mm
        mm.state_path = self._orig_state
        mm.audit_path = self._orig_audit

    def test_check(self):
        r = op_check()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "manim")
        self.assertIn("render", r["ops"])

    def test_version(self):
        r = op_version()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "manim")

    def test_ops(self):
        r = op_ops()
        self.assertTrue(r["ok"])
        self.assertIn("text", r["mobject_types"])
        self.assertIn("create", r["animation_types"])

    def test_scene_new(self):
        state = new_state()
        r = op_scene_new(state, "intro")
        self.assertTrue(r["ok"])
        self.assertEqual(r["scene"], "intro")

    def test_scene_new_duplicate(self):
        state = new_state()
        op_scene_new(state, "intro")
        with self.assertRaises(ManimError):
            op_scene_new(state, "intro")

    def test_scene_new_empty_name(self):
        state = new_state()
        with self.assertRaises(ManimError):
            op_scene_new(state, "")

    def test_scene_list(self):
        state = new_state()
        op_scene_new(state, "a")
        op_scene_new(state, "b")
        r = op_scene_list(state)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertIn("a", r["scenes"])
        self.assertIn("b", r["scenes"])

    def test_scene_show(self):
        state = new_state()
        op_scene_new(state, "s1")
        r = op_scene_show(state, "s1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["scene"], "s1")
        self.assertEqual(r["mobject_count"], 0)

    def test_scene_show_missing(self):
        state = new_state()
        with self.assertRaises(ManimError):
            op_scene_show(state, "nope")

    def test_mobject_add(self):
        state = new_state()
        op_scene_new(state, "s1")
        r = op_mobject_add(state, "s1", "text", "m1",
                           props_json='{"content": "Hello"}')
        self.assertTrue(r["ok"])
        self.assertEqual(r["mobject"], "m1")
        self.assertEqual(r["type"], "text")

    def test_mobject_add_auto_id(self):
        state = new_state()
        op_scene_new(state, "s1")
        r = op_mobject_add(state, "s1", "circle", "", props_json="{}")
        self.assertTrue(r["ok"])
        self.assertIsNotNone(r["mobject"])

    def test_mobject_add_bad_type(self):
        state = new_state()
        op_scene_new(state, "s1")
        with self.assertRaises(ManimError):
            op_mobject_add(state, "s1", "dragon", "m1")

    def test_mobject_list(self):
        state = new_state()
        op_scene_new(state, "s1")
        op_mobject_add(state, "s1", "text", "m1")
        op_mobject_add(state, "s1", "circle", "m2")
        r = op_mobject_list(state, "s1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)

    def test_anim_add(self):
        state = new_state()
        op_scene_new(state, "s1")
        op_mobject_add(state, "s1", "text", "m1")
        r = op_anim_add(state, "s1", "create", "m1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["type"], "create")
        self.assertEqual(r["mobject_id"], "m1")

    def test_anim_add_missing_mobject(self):
        state = new_state()
        op_scene_new(state, "s1")
        with self.assertRaises(ManimError):
            op_anim_add(state, "s1", "create", "nope")

    def test_anim_list(self):
        state = new_state()
        op_scene_new(state, "s1")
        op_mobject_add(state, "s1", "text", "m1")
        op_anim_add(state, "s1", "create", "m1")
        op_anim_add(state, "s1", "fadein", "m1")
        r = op_anim_list(state, "s1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)

    def test_play(self):
        state = new_state()
        op_scene_new(state, "s1")
        op_mobject_add(state, "s1", "text", "m1")
        op_anim_add(state, "s1", "create", "m1")
        r = op_play(state, "s1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 1)
        # animations cleared after play
        r2 = op_anim_list(state, "s1")
        self.assertEqual(r2["count"], 0)

    def test_render_json(self):
        state = new_state()
        op_scene_new(state, "s1")
        op_mobject_add(state, "s1", "text", "m1")
        op_anim_add(state, "s1", "create", "m1")
        op_play(state, "s1")
        r = op_render(state, "s1", "json")
        self.assertTrue(r["ok"])
        self.assertEqual(r["format"], "json")
        parsed = __import__("json").loads(r["result"])
        self.assertEqual(parsed["scene"], "s1")
        self.assertEqual(parsed["frame_count"], 1)

    def test_render_svg(self):
        state = new_state()
        op_scene_new(state, "s1")
        op_mobject_add(state, "s1", "circle", "c1")
        op_anim_add(state, "s1", "create", "c1")
        op_play(state, "s1")
        r = op_render(state, "s1", "svg")
        self.assertTrue(r["ok"])
        self.assertIn("<svg", r["result"])

    def test_render_ascii(self):
        state = new_state()
        op_scene_new(state, "s1")
        op_mobject_add(state, "s1", "text", "m1")
        op_anim_add(state, "s1", "write", "m1")
        op_play(state, "s1")
        r = op_render(state, "s1", "ascii")
        self.assertTrue(r["ok"])
        self.assertIn("ASCII", r["result"])

    def test_render_bad_fmt(self):
        state = new_state()
        op_scene_new(state, "s1")
        with self.assertRaises(ManimError):
            op_render(state, "s1", "pdf")

    def test_wait(self):
        state = new_state()
        op_scene_new(state, "s1")
        r = op_wait(state, "s1", "2.5")
        self.assertTrue(r["ok"])
        self.assertEqual(r["wait_seconds"], 2.5)

    def test_camera(self):
        state = new_state()
        op_scene_new(state, "s1")
        r = op_camera(state, "s1", "1280", "720", "60")
        self.assertTrue(r["ok"])
        self.assertEqual(r["camera"]["width"], 1280)
        self.assertEqual(r["camera"]["height"], 720)
        self.assertEqual(r["camera"]["fps"], 60)

    def test_report_stats(self):
        state = new_state()
        op_scene_new(state, "s1")
        r = handle_manim_command("report")
        self.assertTrue(r["ok"])
        r = handle_manim_command("stats")
        self.assertTrue(r["ok"])

    def test_clean_confirm_gated(self):
        r = handle_manim_command("clean")
        self.assertFalse(r["ok"])
        r = handle_manim_command("clean", confirm="yes")
        self.assertTrue(r["ok"])

    def test_state_persist(self):
        import brain.manim_layer as mm
        s = mm.new_state()
        mm.save_state(s)
        s2 = mm.load_state()
        self.assertEqual(s2["version"], 1)

    def test_new_mobject_defaults(self):
        m = _new_mobject("circle", "c1", {})
        self.assertEqual(m["type"], "circle")
        self.assertEqual(m["props"]["radius"], 1.0)
        self.assertEqual(m["props"]["color"], "blue")

    def test_new_animation(self):
        a = _new_animation("fadein", "m1", {"duration": 1.0})
        self.assertEqual(a["type"], "fadein")
        self.assertEqual(a["mobject_id"], "m1")


class ManimDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.manim_layer as mm
        self._orig_state = mm.state_path
        self._orig_audit = mm.audit_path
        mm.state_path = lambda: Path(self.tmp.name) / "manim_state.json"
        mm.audit_path = lambda: Path(self.tmp.name) / "manim_audit.jsonl"

    def tearDown(self):
        import brain.manim_layer as mm
        mm.state_path = self._orig_state
        mm.audit_path = self._orig_audit

    def test_tool_manim_scene_new(self):
        out = tool_manim(op="scene_new", name="demo")
        self.assertIn("demo", out)

    def test_tool_manim_mobject_add(self):
        tool_manim(op="scene_new", name="demo")
        out = tool_manim(op="mobject_add", scene="demo", type="square",
                         id="s1")
        self.assertIn("s1", out)

    def test_tool_manim_play(self):
        tool_manim(op="scene_new", name="demo")
        tool_manim(op="mobject_add", scene="demo", type="text", id="t1")
        tool_manim(op="anim_add", scene="demo", type="create", mobject_id="t1")
        out = tool_manim(op="play", scene="demo")
        self.assertIn("1", out)

    def test_tool_manim_unknown_op(self):
        out = tool_manim(op="bogus")
        self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
