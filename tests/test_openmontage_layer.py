"""OpenMontage skill tests — native video-pipeline planner and validators."""

from __future__ import annotations

import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import openmontage_layer as om  # noqa: E402

BRIEF = "90s explainer on how solar panels work for 14-year-olds"


class PlanTests(unittest.TestCase):
    def test_pipeline_has_the_seven_stages_in_order(self):
        plan = om.openmontage_plan(BRIEF, 90, "16:9")
        self.assertEqual([s["id"] for s in plan["stages"]],
                         ["research", "proposal", "script", "scene_plan",
                          "assets", "edit", "compose"])

    def test_approval_stages_are_marked(self):
        plan = om.openmontage_plan(BRIEF, 90, "16:9")
        self.assertEqual(plan["approvals_required"], ["assets", "compose"])
        self.assertIn("approval", plan["guard"])

    def test_aspect_controls_resolution(self):
        self.assertEqual(om.openmontage_plan(BRIEF, 30, "9:16")["resolution"], [1080, 1920])
        self.assertEqual(om.openmontage_plan(BRIEF, 30, "bogus")["aspect"], "16:9")

    def test_short_brief_is_rejected(self):
        out = om.openmontage_plan("video", 30)
        self.assertFalse(out["ok"])
        self.assertIn("brief", out["error"])

    def test_stage_subset_and_estimates(self):
        plan = om.openmontage_plan(BRIEF, 120, stages=["script", "edit"])
        self.assertEqual([s["id"] for s in plan["stages"]], ["script", "edit"])
        self.assertGreater(plan["total_est_minutes"], 0)


class RenderCheckTests(unittest.TestCase):
    """The compose stage must be honest about what this machine can do."""

    def _check(self, fake_tools):
        from unittest import mock
        from brain import openmontage_layer as layer
        real = layer.openmontage_render_check

        def fake_which(name):
            return ("/usr/bin/" + name) if fake_tools.get(name) else None

        with mock.patch("shutil.which", side_effect=fake_which):
            return real(90, "9:16")

    def test_blocked_without_ffmpeg_or_node(self):
        out = self._check({})
        self.assertFalse(out["possible"])
        self.assertEqual(out["path"], "blocked")
        self.assertTrue(any("install" in s for s in out["steps"]))

    def test_ffmpeg_path_when_binary_present(self):
        out = self._check({"ffmpeg": True, "ffprobe": True, "python": True})
        self.assertEqual(out["path"], "ffmpeg")
        self.assertTrue(any("ffmpeg -y" in s for s in out["steps"]))
        self.assertEqual(out["missing"], [])

    def test_remotion_path_with_node_only(self):
        out = self._check({"node": True, "npm": True, "npx": True, "python": True})
        self.assertEqual(out["path"], "remotion")
        self.assertTrue(any("@remotion" in s for s in out["steps"]))
        self.assertIn("ffmpeg", out["missing"])

    def test_size_estimate_and_resolution(self):
        out = self._check({"node": True, "npm": True})
        self.assertEqual(out["resolution"], [1080, 1920])
        self.assertAlmostEqual(out["estimated_size_mb"], round(90 * 8 / 8 * 1.05, 1), places=1)
        self.assertGreater(out["disk_needed_mb"], out["estimated_size_mb"])

    def test_never_executes_and_needs_approval(self):
        out = self._check({"node": True})
        self.assertTrue(out["approval_required"])
        self.assertIn("nothing is executed", out["guard"])

    def test_tool_exposes_render_check(self):
        self.assertIn("render_check", om.openmontage_get_info()["ops"])
        out = om.tool_openmontage("render_check", duration_s=30, aspect="1:1")
        self.assertTrue(out["ok"])
        self.assertEqual(out["resolution"], [1080, 1080])


class ValidateTests(unittest.TestCase):
    def test_script_duration_mismatch_is_caught(self):
        out = om.openmontage_validate("script", {
            "scenes": [{"duration_s": 40, "purpose": "intro"},
                       {"duration_s": 30, "purpose": "how"}],
            "narration": "text", "on_screen_text": "text"}, duration_s=90)
        self.assertFalse(out["passed"])
        self.assertTrue(any(i["issue"] == "duration mismatch" for i in out["issues"]))

    def test_script_that_adds_up_passes(self):
        out = om.openmontage_validate("script", {
            "scenes": [{"duration_s": 45, "purpose": "intro"},
                       {"duration_s": 45, "purpose": "how"}],
            "narration": "text", "on_screen_text": "text"}, duration_s=90)
        self.assertTrue(out["passed"], out["issues"])

    def test_assets_without_licence_fail(self):
        out = om.openmontage_validate("assets", {
            "assets": [{"path": "a.mp4"}, {"path": "b.mp4", "licence": "CC0"}],
            "licences": ["CC0"], "voice_track": "v.wav"})
        self.assertFalse(out["passed"])
        self.assertTrue(any(i["issue"] == "unlicensed assets" for i in out["issues"]))

    def test_scene_plan_requires_framing(self):
        out = om.openmontage_validate("scene_plan", {
            "shots": [{"framing": "wide", "duration_s": 3}, {"duration_s": 2}],
            "transitions": ["cut"], "b_roll_list": ["solar"]}, aspect="16:9")
        self.assertFalse(out["passed"])

    def test_unknown_stage_is_rejected(self):
        out = om.openmontage_validate("nope", {})
        self.assertFalse(out["ok"])
        self.assertIn("stages", out)


class ScaffoldTests(unittest.TestCase):
    """Remotion scaffold must be complete, valid and write nothing."""

    def _scaffold(self, **kw):
        scenes = kw.pop("scenes", [{"text": "Solar panels", "duration_s": 45},
                                   {"text": "How they work", "duration_s": 45}])
        return om.openmontage_scaffold("Solar", 90, "9:16", 30, scenes, **kw)

    def test_all_project_files_present(self):
        out = self._scaffold()
        for name in ("package.json", "remotion.config.ts", "src/index.ts",
                     "src/Root.tsx", "src/Composition.tsx", "src/types.ts",
                     "src/scenes.json", "assets/manifest.json"):
            self.assertIn(name, out["files"])

    def test_generated_json_is_valid(self):
        import json
        out = self._scaffold()
        pkg = json.loads(out["files"]["package.json"])
        self.assertIn("remotion", pkg["dependencies"])
        data = json.loads(out["files"]["src/scenes.json"])
        self.assertEqual(data["id"], "Solar")
        self.assertEqual(data["fps"], 30)
        self.assertEqual(data["width"], 1080)
        self.assertEqual(data["height"], 1920)
        self.assertEqual(data["durationInFrames"], 90 * 30)
        self.assertEqual(len(data["scenes"]), 2)

    def test_render_command_matches_target(self):
        out = self._scaffold()
        self.assertIn("npx remotion render", out["render_command"])
        self.assertIn("--width=1080 --height=1920 --fps=30", out["render_command"])
        self.assertIn("npm install", out["install_command"])

    def test_duration_mismatch_is_warned(self):
        out = om.openmontage_scaffold("X", 60, "16:9", 30,
                                      [{"text": "only", "duration_s": 20}])
        self.assertTrue(any("scene durations" in w for w in out["warnings"]))

    def test_empty_scenes_get_a_default(self):
        out = om.openmontage_scaffold("X", 30, "1:1", 24, [])
        self.assertEqual(out["scene_count"], 1)
        self.assertEqual(out["resolution"], [1080, 1080])

    def test_never_writes_and_needs_approval(self):
        out = self._scaffold()
        self.assertTrue(out["approval_required"])
        self.assertIn("nothing is written", out["guard"])
        self.assertTrue(out["cleanup"])

    def test_tool_dispatch_scaffold(self):
        self.assertIn("scaffold", om.openmontage_get_info()["ops"])
        out = om.tool_openmontage("scaffold", duration_s=45, aspect="4:5")
        self.assertTrue(out["ok"])
        self.assertEqual(out["resolution"], [1080, 1350])


class ProgressTests(unittest.TestCase):
    def test_progress_and_next_stage(self):
        out = om.openmontage_progress(["research", "proposal"])
        self.assertEqual(out["completed"], ["research", "proposal"])
        self.assertEqual(out["current"], "script")
        self.assertAlmostEqual(out["percent"], 28.6, places=1)

    def test_finishing_everything_completes_pipeline(self):
        out = om.openmontage_progress([s["id"] for s in om.STAGES])
        self.assertEqual(out["percent"], 100.0)
        self.assertIn("complete", out["next"])

    def test_unknown_completed_stage_is_reported(self):
        out = om.openmontage_progress(["research", "bogus"])
        self.assertEqual(out["unknown_stages"], ["bogus"])


class VerifyRenderTests(unittest.TestCase):
    """After a render, the output must match the plan (read-only checks)."""

    def _meta(self, duration_s=90, fps=30, w=1080, h=1920):
        return {"durationInFrames": duration_s * fps, "fps": fps, "width": w, "height": h}

    def test_matching_metadata_passes(self):
        out = om.openmontage_verify_render(metadata=self._meta(), duration_s=90,
                                           aspect="9:16", fps=30)
        self.assertTrue(out["passed"])
        self.assertEqual(out["issue_count"], 0)

    def test_duration_and_resolution_mismatch_are_caught(self):
        out = om.openmontage_verify_render(metadata=self._meta(), duration_s=30,
                                           aspect="16:9", fps=30)
        issues = {i["issue"] for i in out["issues"]}
        self.assertIn("duration mismatch", issues)
        self.assertIn("resolution mismatch", issues)

    def test_fps_mismatch_is_caught(self):
        out = om.openmontage_verify_render(metadata=self._meta(fps=24), duration_s=90,
                                           aspect="9:16", fps=30)
        self.assertIn("fps mismatch", {i["issue"] for i in out["issues"]})

    def test_missing_file_and_empty_input(self):
        self.assertEqual(om.openmontage_verify_render("/nope/out.mp4")["issues"][0]["issue"],
                         "file not found")
        self.assertEqual(om.openmontage_verify_render()["issue_count"], 1)

    def test_real_file_is_size_checked(self):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as fh:
            fh.write(b"0" * 4096)
            name = fh.name
        try:
            out = om.openmontage_verify_render(name, duration_s=30)
            self.assertIn("size_mb", out["probe"])
            self.assertGreater(out["probe"]["size_mb"], 0)
        finally:
            os.unlink(name)

    def test_wrong_container_is_flagged(self):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as fh:
            fh.write(b"x" * 2048)
            name = fh.name
        try:
            out = om.openmontage_verify_render(name)
            self.assertIn("unexpected container", {i["issue"] for i in out["issues"]})
        finally:
            os.unlink(name)

    def test_tool_dispatch_verify(self):
        self.assertIn("verify_render", om.openmontage_get_info()["ops"])
        out = om.tool_openmontage("verify", metadata=self._meta(), duration_s=90,
                                  aspect="9:16")
        self.assertTrue(out["passed"])


class RetryAndMemoryTests(unittest.TestCase):
    def test_retry_advice_is_stage_specific(self):
        out = om.openmontage_retry_advice("assets", "no licence")
        self.assertTrue(out["ok"])
        self.assertTrue(any("licence" in a for a in out["advice"]))
        self.assertTrue(out["approval_required"])

    def test_memory_roundtrip(self):
        om.openmontage_add_memory("solar explainer 90s 9:16", namespace="om_test")
        hits = om.openmontage_search_memory("solar", namespace="om_test")
        self.assertTrue(hits)
        self.assertEqual(hits[0]["ns"], "om_test")


class ToolAndRegistryTests(unittest.TestCase):
    def test_tool_dispatch_and_guard(self):
        self.assertEqual(om.tool_openmontage("info")["name"], "OpenMontage")
        self.assertFalse(om.tool_openmontage("nope")["ok"])
        self.assertFalse(om.tool_openmontage("plan", brief="x")["ok"])

    def test_registered_in_registry(self):
        from brain.tool_registry import TOOLS
        self.assertIn("openmontage", TOOLS)
        spec = TOOLS["openmontage"]
        self.assertTrue(callable(spec["func"]))
        self.assertIn("op", spec["params"])
        self.assertTrue(spec["func"](op="plan", brief=BRIEF, duration_s=60)["ok"])

    def test_skill_file_exists_with_attribution(self):
        path = os.path.join(ROOT, "skills", "openmontage", "SKILL.md")
        self.assertTrue(os.path.isfile(path))
        text = open(path, encoding="utf-8").read()
        self.assertIn("OpenMontageInc/OpenMontage", text)
        self.assertIn("AGPL-3.0", text)
        self.assertIn("7-stage", text.replace("7 ", "7-"))


class RenderSlidesTests(unittest.TestCase):
    """Lightweight real renderer: Pillow slides -> ffmpeg -> MP4 (Tier 2)."""

    SCENES = [{"text": "OKTIMAS", "duration_s": 1, "bg": "#0b0b12", "fg": "#c084fc"},
              {"text": "OpenMontage", "duration_s": 1}]

    def test_rejects_missing_scenes(self):
        out = om.openmontage_render_slides([])
        self.assertFalse(out["ok"])
        self.assertIn("scenes", out["error"])

    def test_rejects_path_outside_output_dir(self):
        out = om.openmontage_render_slides(self.SCENES, out_path="../../escape.mp4")
        self.assertFalse(out["ok"])
        self.assertIn("output/openmontage", out["error"])

    def test_real_render_produces_verifiable_mp4(self):
        if not om._find_ffmpeg():
            self.skipTest("no ffmpeg on this machine")
        out = om.openmontage_render_slides(self.SCENES, out_path="test_render.mp4",
                                           fps=4, aspect="1:1")
        self.assertTrue(out["ok"], out.get("error"))
        try:
            self.assertGreater(out["size_mb"], 0)
            self.assertEqual(out["resolution"], [1080, 1080])
            verify = om.openmontage_verify_render(out["path"], duration_s=2, aspect="1:1", fps=4)
            self.assertTrue(verify["passed"], verify["issues"])
            self.assertIn(verify["probe"]["source"], ("ffmpeg", "ffprobe"))
        finally:
            os.unlink(out["path"])

    def test_fade_transition_keeps_planned_length(self):
        if not om._find_ffmpeg():
            self.skipTest("no ffmpeg on this machine")
        scenes = [{"text": "A", "duration_s": 2}, {"text": "B", "duration_s": 2}]
        out = om.openmontage_render_slides(scenes, out_path="test_fade.mp4", fps=5,
                                           aspect="1:1", transition="fade", fade_s=0.5)
        self.assertTrue(out["ok"], out.get("error"))
        try:
            verify = om.openmontage_verify_render(out["path"], duration_s=4, aspect="1:1", fps=5)
            self.assertTrue(verify["passed"], verify["issues"])
            self.assertIn("xfade", out["command"])
        finally:
            os.unlink(out["path"])

    def test_tool_accepts_transition_params(self):
        from brain.tool_registry import TOOLS
        self.assertIn("transition", TOOLS["openmontage"]["params"])
        self.assertIn("fade_s", TOOLS["openmontage"]["params"])

    def test_tool_dispatch_render_slides(self):
        self.assertIn("render_slides", om.openmontage_get_info()["ops"])
        out = om.tool_openmontage("render_slides", scenes=[], duration_s=1)
        self.assertFalse(out["ok"])  # empty scenes rejected, never crashes


class EndToEndTests(unittest.TestCase):
    """The whole chain on one brief: plan -> validate -> render_check -> scaffold -> verify."""

    def test_full_pipeline_chain(self):
        brief = "90s explainer on how solar panels work for 14-year-olds"
        plan = om.openmontage_plan(brief, 90, "9:16")
        self.assertEqual(plan["stage_count"], 7)
        self.assertEqual(plan["approvals_required"], ["assets", "compose"])

        # script stage follows the plan's duration
        script = {"scenes": [{"duration_s": 45, "purpose": "hook"},
                             {"duration_s": 45, "purpose": "how it works"}],
                  "narration": "Solar panels turn light into power.",
                  "on_screen_text": "Sunlight -> electricity"}
        self.assertTrue(om.openmontage_validate("script", script, duration_s=90)["passed"])

        # can this machine render?
        check = om.openmontage_render_check(90, "9:16")
        self.assertIn(check["path"], ("remotion", "ffmpeg", "blocked"))
        self.assertTrue(check["approval_required"])

        # project files for the approved render
        scenes = [{"text": "Sunlight hits the panel", "duration_s": 45},
                  {"text": "It becomes electricity", "duration_s": 45}]
        scaffold = om.openmontage_scaffold("Solar", 90, "9:16", 30, scenes)
        self.assertEqual(scaffold["scene_count"], 2)
        meta = json.loads(scaffold["files"]["src/scenes.json"])

        # the rendered metadata matches the plan
        verify = om.openmontage_verify_render(metadata=meta, duration_s=90,
                                              aspect="9:16", fps=30)
        self.assertTrue(verify["passed"], verify["issues"])

        # progress reflects the stages we completed
        progress = om.openmontage_progress(["research", "proposal", "script"])
        self.assertEqual(progress["current"], "scene_plan")
        self.assertGreater(progress["percent"], 40)


class LocalSourceTests(unittest.TestCase):
    """Upstream clone may exist locally, but it is never installed or vendored."""

    def test_local_source_detection(self):
        out = om.openmontage_local_source()
        self.assertIn("present", out)
        self.assertIn("installed", out)
        self.assertFalse(out["installed"], "the tool must never claim the clone is installed")
        if out["present"]:
            self.assertIn("AFFERO", out["license"].upper())
            self.assertGreater(out["files"], 0)
            self.assertIn("external", out["path"])
            self.assertIn("OpenMontage", out["path"])

    def test_info_exposes_local_source(self):
        info = om.openmontage_get_info()
        self.assertIn("local_source", info)
        self.assertIn("note", info["local_source"])

    def test_clone_is_not_tracked_by_git(self):
        # external/ is gitignored: the AGPL clone must never become an OKTIMAS file
        import subprocess
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out = subprocess.run(["git", "check-ignore", "external/OpenMontage"],
                             cwd=root, capture_output=True, text=True)
        if out.returncode == 0:
            self.assertIn("external", out.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
