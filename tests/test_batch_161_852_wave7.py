"""Tests for Hassan's third list, wave 7 (#461-#510).

Vision toolkits, the local voice stack and talking-head generation.

Proved here:
  * curated table is inside the wave range and resolves against the list
  * every curated repo has a manifest row, module and tool; no invisible rows
  * op params never collide with run_op positionals
  * every op runs on real input with real values
  * the safety that matters: face ID without consent is blocked, voice cloning
    is blocked, tiling overlap arithmetic, resolution² render budgets, ASR
    costs, and "consent_required" on every talking-head op

Run: python scripts/run_tests.py tests.test_batch_161_852_wave7
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch461_impl as b461  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_461_510 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_461_510 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE7_NUMS = list(range(461, 511))


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class CuratedWave7Tests(unittest.TestCase):
    def test_curated_numbers_inside_wave_seven(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(WAVE7_NUMS))
        self.assertEqual(len(specs.covered_numbers()), len(specs.BATCH_SPECS))

    def test_every_curated_slug_exists_in_the_list(self):
        by_num = ub.by_num()
        known = set(er.DOMAIN_OPS)
        for num in specs.covered_numbers():
            self.assertIn(num, by_num)
            name, domain, summary, extra_ops = specs.BATCH_SPECS[num]
            self.assertTrue(name and summary)
            self.assertIn(domain, known, "unknown domain %r" % domain)
            for op in extra_ops:
                self.assertIn(op, er.OP_IMPL, "unknown extra op %r" % op)

    def test_aggregate_sees_seven_waves(self):
        self.assertIn(7, all_specs.DONE_WAVES)


class VocabularyTests(unittest.TestCase):
    def test_wave_seven_ops_resolve(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)

    def test_no_positional_collisions(self):
        forbidden = {"spec", "op", "kwargs", "self"}
        for op, params in domains.OP_PARAMS.items():
            self.assertEqual(forbidden & set(params), set(), "op %r collides" % op)

    def test_voice_ops_are_namespaced(self):
        """asr_plan/tts_plan already belong to media_impl; the voice stack must not
        steal those names."""
        self.assertEqual(er.OP_IMPL["asr_plan"].split(":")[0], "media_impl")
        self.assertEqual(er.OP_IMPL["tts_plan"].split(":")[0], "media_impl")
        self.assertEqual(er.OP_IMPL["voice_asr_plan"].split(":")[0], "batch461_impl")
        self.assertEqual(er.OP_IMPL["voice_tts_plan"].split(":")[0], "batch461_impl")


class ManifestTests(unittest.TestCase):
    def test_every_curated_repo_has_row_module_tool(self):
        rows = _manifest()
        have = {str(r.get("slug", "")).lower() for r in rows}
        tools = tool_registry.TOOLS
        for num in specs.covered_numbers():
            slug = ub.by_num()[num]["slug"]
            self.assertIn(slug.lower(), have, "no row for %s" % slug)
            spec = next(r for r in rows if str(r.get("slug", "")).lower() == slug.lower())
            ident = er.slug_of(spec)
            module = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertEqual(module.INFO["slug"], spec["slug"])
            demo = getattr(module, "%s_run" % ident)("demo")
            self.assertTrue(demo.get("ok"), "%s demo failed: %r" % (slug, demo))
            self.assertIn("empire_" + ident, tools)

    def test_no_invisible_manifest_rows(self):
        from brain import programme_canon as canon
        wanted = canon.canonical_set()
        invisible = [r["slug"] for r in _manifest()
                     if str(r.get("slug", "")).lower() not in wanted]
        self.assertEqual(invisible, [])

    def test_rows_sequential_unique(self):
        rows = _manifest()
        self.assertEqual([r["num"] for r in rows], list(range(1, len(rows) + 1)))
        slugs = [str(r.get("slug", "")).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))


class VisionToolkitTests(unittest.TestCase):
    def test_model_choice_by_task(self):
        det = b461.model_zoo_plan("detection", 5000, 10, 30, "gpu")["recommended"]
        seg = b461.model_zoo_plan("segmentation", 5000, 10, 30, "gpu")["recommended"]
        self.assertIn(seg, ("fastsam", "mask2former", "grounded-sam"))
        self.assertIn(det, ("yolox", "rf-detr", "grounding-dino"))

    def test_small_dataset_picks_small_model(self):
        out = b461.model_zoo_plan("classification", 500, 10, 0, "gpu")
        self.assertEqual(out["tier"], "small")

    def test_many_classes_picks_open_vocab(self):
        out = b461.model_zoo_plan("detection", 10000, 1000, 30, "gpu")
        self.assertEqual(out["tier"], "open_vocab")

    def test_unknown_task_rejected(self):
        out = b461.model_zoo_plan("teleport", 100, 1, 0, "gpu")
        self.assertFalse(out["ok"])

    def test_cpu_tight_budget_warns(self):
        out = b461.model_zoo_plan("detection", 5000, 10, 20, "cpu")
        self.assertTrue(out["warnings"])

    def test_tracking_association_grows_quadratically(self):
        few = b461.tracking_plan(10, 30, 10, False)["association_ops"]
        many = b461.tracking_plan(20, 30, 10, False)["association_ops"]
        self.assertEqual(many, few * 4)

    def test_reid_changes_recommendation(self):
        out = b461.tracking_plan(20, 30, 60, True)
        self.assertEqual(out["recommended"], "bot-sort")

    def test_embedding_index_by_size(self):
        small = b461.embedding_plan(100000, 768)["recommended_index"]
        big = b461.embedding_plan(5000000, 768)["recommended_index"]
        self.assertEqual(small, "hnsw")
        self.assertEqual(big, "ivf_pq")

    def test_embedding_size_math(self):
        out = b461.embedding_plan(1000000, 768)
        # 1e6 * 768 * 4 bytes = 2.86 GiB
        self.assertAlmostEqual(out["vectors_gb"], 2.86, places=1)

    def test_tiling_arithmetic(self):
        out = b461.tiling_plan(8000, 6000, 640, 0.2)
        self.assertEqual(out["stride"], 512)
        self.assertGreater(out["tiles"], 100)
        self.assertGreater(out["redundancy"], 1.0)

    def test_tiling_no_overlap_still_covers(self):
        out = b461.tiling_plan(1000, 1000, 500, 0.0)
        self.assertEqual(out["tiles"], 4)


class FacePrivacyTests(unittest.TestCase):
    def test_detection_only_needs_no_consent(self):
        out = b461.face_pipeline_plan(1000, "detect faces", {})
        self.assertFalse(out["identifying"])
        self.assertEqual(out["problems"], [])

    def test_identification_without_consent_is_blocked(self):
        out = b461.face_pipeline_plan(1000, "identify people", {})
        self.assertTrue(out["identifying"])
        self.assertEqual(out["verdict"], "blocked by privacy rules")

    def test_identification_with_consent_and_retention_passes(self):
        out = b461.face_pipeline_plan(
            1000, "identify people",
            {"consent": True, "retention_days": 30, "on_device": True})
        self.assertEqual(out["problems"], [])

    def test_consent_but_no_retention_is_blocked(self):
        out = b461.face_pipeline_plan(
            1000, "identify people", {"consent": True, "retention_days": 0})
        self.assertTrue(out["problems"])

    def test_hard_rules_always_present(self):
        out = b461.face_pipeline_plan(10, "detect", {})
        self.assertIn("on-device processing by default", out["hard_rules"])


class VoiceTests(unittest.TestCase):
    def test_asr_offline_engine_has_no_upload_warning(self):
        out = b461.asr_plan(10, "ur", 0.1, "whisper")
        self.assertEqual(out["warnings"], [])
        self.assertTrue(out["offline"])

    def test_cloud_asr_warns_about_upload(self):
        out = b461.asr_plan(10, "en", 0.05, "cloud")
        self.assertTrue(out["warnings"])

    def test_asr_process_time_scales(self):
        one = b461.asr_plan(1, "en", 0.5, "whisper")["process_hours"]
        ten = b461.asr_plan(10, "en", 0.5, "whisper")["process_hours"]
        self.assertAlmostEqual(ten, one * 10, places=1)

    def test_unknown_asr_engine_rejected(self):
        out = b461.asr_plan(10, "en", 0, "telepathy")
        self.assertFalse(out["ok"])

    def test_tts_duration_estimate(self):
        out = b461.tts_plan(15000, ["en"], "kokoro", "default")
        # 15000 chars ~ 3000 words ~ 20 minutes at 150 wpm
        self.assertAlmostEqual(out["estimated_minutes"], 20.0, places=0)

    def test_voice_cloning_is_blocked(self):
        out = b461.tts_plan(1000, ["en"], "kokoro", "clone:alice")
        self.assertTrue(out["cloning"])
        self.assertEqual(out["verdict"], "blocked: consent required")

    def test_wakeword_budget_scales(self):
        strict = b461.wakeword_plan(["oktimas"], 0.1, "cpu")
        loose = b461.wakeword_plan(["oktimas"], 5.0, "cpu")
        self.assertGreater(strict["expected_hours_between_false_accepts"],
                           loose["expected_hours_between_false_accepts"])

    def test_multi_phrase_picks_openwakeword(self):
        out = b461.wakeword_plan(["oktimas", "hey oktimas"], 1.0, "cpu")
        self.assertEqual(out["recommended"], "openwakeword")

    def test_assistant_latency_budget_sums(self):
        out = b461.voice_assistant_plan(["timer"], "whisper", "kokoro",
                                        "openwakeword")
        budget = out["latency_budget_ms"]
        parts = sum(v for k, v in budget.items() if k != "total")
        self.assertEqual(budget["total"], parts)

    def test_assistant_requires_confirmation_rule(self):
        out = b461.voice_assistant_plan(["timer"], "whisper", "kokoro", "x")
        self.assertTrue(any("confirmation" in r for r in out["rules"]))

    def test_alignment_flags_impossible_rate(self):
        out = b461.alignment_plan_speech(60, 1000, "en")
        self.assertTrue(out["warnings"])

    def test_alignment_normal_rate_is_clean(self):
        out = b461.alignment_plan_speech(600, 1500, "en")
        self.assertEqual(out["warnings"], [])


class TalkingHeadTests(unittest.TestCase):
    def test_render_time_scales_with_resolution(self):
        low = b461.talking_head_plan(10, 256, "gpu")["render_minutes"]
        high = b461.talking_head_plan(10, 512, "gpu")["render_minutes"]
        self.assertGreater(high, low * 2)

    def test_cpu_is_far_slower(self):
        gpu = b461.talking_head_plan(10, 512, "gpu")["render_minutes"]
        cpu = b461.talking_head_plan(10, 512, "cpu")["render_minutes"]
        self.assertGreater(cpu, gpu * 5)

    def test_talking_head_states_consent_rule(self):
        out = b461.talking_head_plan(10, 512, "gpu")
        self.assertTrue(any("consent" in r for r in out["rules"]))

    def test_lip_sync_trims_to_shorter(self):
        out = b461.lip_sync_plan(20, 30, 96)
        self.assertEqual(out["usable_seconds"], 20.0)

    def test_lip_sync_flags_mismatch(self):
        out = b461.lip_sync_plan(20, 30, 96)
        self.assertTrue(out["warnings"])

    def test_lip_sync_requires_consent(self):
        self.assertTrue(b461.lip_sync_plan(10, 10, 96)["consent_required"])

    def test_portrait_requires_consent(self):
        self.assertTrue(b461.portrait_plan(1, 10, "gpu")["consent_required"])

    def test_portrait_hard_rules(self):
        out = b461.portrait_plan(1, 10, "gpu")
        self.assertTrue(any("consent" in r for r in out["hard_rules"]))


if __name__ == "__main__":
    unittest.main()
