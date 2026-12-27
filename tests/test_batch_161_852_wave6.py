"""Tests for Hassan's third list, wave 6 (#411-#460).

Autograding/judges, bioinformatics, single-cell, protein/omics and computer
vision.

Proved here:
  * curated table is inside the wave range and resolves against the list
  * every curated repo has a manifest row, module and tool; no invisible rows
  * op params never collide with run_op positionals
  * every op runs on real input with real computed values
  * the science that matters: aligner choice by read length, coverage bars for
    germline vs somatic, sparse vs dense single-cell math, quadratic structure
    memory, model max-length windows, detection memory scales with resolution²,
    and graders must isolate untrusted submissions

Run: python scripts/run_tests.py tests.test_batch_161_852_wave6
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch411_impl as b411  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_411_460 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_411_460 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE6_NUMS = list(range(411, 461))


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class CuratedWave6Tests(unittest.TestCase):
    def test_curated_numbers_inside_wave_six(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(WAVE6_NUMS))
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

    def test_aggregate_sees_six_waves(self):
        self.assertIn(6, all_specs.DONE_WAVES)
        self.assertTrue(set(specs.covered_numbers()) <= set(all_specs.BATCH_SPECS))


class VocabularyTests(unittest.TestCase):
    def test_wave_six_ops_resolve(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)

    def test_no_positional_collisions(self):
        forbidden = {"spec", "op", "kwargs", "self"}
        for op, params in domains.OP_PARAMS.items():
            self.assertEqual(forbidden & set(params), set(), "op %r collides" % op)

    def test_wave_six_owns_its_ops(self):
        for op in domains.OP_IMPL:
            self.assertEqual(er.OP_IMPL[op].split(":")[0], "batch411_impl")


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


class AssessmentTests(unittest.TestCase):
    def test_grader_isolates_untrusted_submissions(self):
        out = b411.grader_plan(120, ["a", "b"], "python")
        joined = " ".join(out["isolation"])
        self.assertIn("container", joined)
        self.assertIn("no network", joined)

    def test_grader_time_estimate_scales(self):
        few = b411.grader_plan(10, ["a"], "python")["estimated_minutes"]
        many = b411.grader_plan(100, ["a"], "python")["estimated_minutes"]
        self.assertGreater(many, few)

    def test_grader_needs_tests(self):
        out = b411.grader_plan(10, [], "python")
        self.assertFalse(out["ok"])

    def test_contest_submission_math(self):
        out = b411.contest_policy(40, 8, 180)
        self.assertEqual(out["max_submissions"], 320)
        self.assertIn("freeze", out)

    def test_testcase_plan_names_missing_edges(self):
        out = b411.testcase_plan("def f(n): return n", ["empty or zero"], 2000)
        self.assertIn("maximum size", out["missing_edge_cases"])

    def test_testcase_detects_nested_loops(self):
        out = b411.testcase_plan("for i in x:\n  for j in y:\n    pass\n", [], 2000)
        self.assertIn("O(n^2)", out["complexity_hint"])

    def test_rubric_points_sum_to_max(self):
        out = b411.rubric_plan([{"name": "correct", "weight": 60},
                                {"name": "clear", "weight": 40}], 100)
        total = sum(c["points"] for c in out["criteria"])
        self.assertAlmostEqual(total, 100.0, places=1)
        self.assertEqual(out["problems"], [])

    def test_rubric_flags_bad_weights(self):
        out = b411.rubric_plan([{"name": "a", "weight": 30}], 100)
        self.assertTrue(out["problems"])


class BioinformaticsTests(unittest.TestCase):
    def test_fastq_size_math(self):
        out = b411.seq_qc_plan(20000000, 150, 32)
        self.assertEqual(out["total_bases"], 3000000000)
        self.assertGreater(out["estimated_fastq_gb"], 0.9)

    def test_low_quality_is_flagged(self):
        out = b411.seq_qc_plan(1000000, 150, 12)
        self.assertTrue(out["problems"])

    def test_long_reads_pick_long_read_aligner(self):
        out = b411.alignment_plan(3100, 100000, 5000, "")
        self.assertEqual(out["tool"], "minimap2")

    def test_short_reads_pick_bwa(self):
        out = b411.alignment_plan(3100, 50000000, 150, "")
        self.assertEqual(out["tool"], "bwa-mem2")

    def test_star_rejected_for_long_reads(self):
        out = b411.alignment_plan(3100, 100000, 5000, "star")
        self.assertTrue(out["problems"])

    def test_index_memory_is_estimated(self):
        out = b411.alignment_plan(3100, 50000000, 150, "bwa-mem2")
        self.assertGreater(out["index_gb"], 5.0)
        self.assertGreaterEqual(out["ram_gb"], out["index_gb"])

    def test_low_coverage_blocks_germline_confidence(self):
        out = b411.variant_calling_plan(5, 3, "gatk")
        self.assertFalse(out["germline_ok"])
        self.assertTrue(out["problems"])

    def test_high_coverage_allows_somatic(self):
        out = b411.variant_calling_plan(80, 6, "")
        self.assertTrue(out["somatic_ok"])

    def test_rna_quant_picks_salmon(self):
        out = b411.rna_quant_plan(30000000, 200000, True)
        self.assertEqual(out["recommended"], "salmon")

    def test_pipeline_fit_detects_missing_ram(self):
        out = b411.pipeline_resources([{"name": "align", "cpu": 32, "ram_gb": 256}],
                                      100, 8, 16)
        self.assertFalse(out["fits"])

    def test_pipeline_disk_is_triple_the_data(self):
        out = b411.pipeline_resources([{"name": "qc", "cpu": 2, "ram_gb": 4}],
                                      100, 8, 16)
        self.assertEqual(out["estimated_disk_gb"], 300.0)


class SingleCellTests(unittest.TestCase):
    def test_sparse_is_much_smaller_than_dense(self):
        """50k cells x 20k genes: dense is 4 GB, sparse (~6% nonzero) ~0.7 GB."""
        out = b411.scrna_plan(50000, 20000, "10x")
        self.assertAlmostEqual(out["dense_gb"], 4.0, places=0)
        self.assertLess(out["sparse_gb"], out["dense_gb"] / 4)

    def test_large_dense_dataset_is_warned(self):
        out = b411.scrna_plan(500000, 30000, "10x")
        self.assertTrue(out["warnings"])

    def test_qc_thresholds_set(self):
        out = b411.qc_thresholds(50000, 10, 200)
        self.assertEqual(out["thresholds"]["min_genes_per_cell"], 200)
        self.assertIn("max_mito_pct", out["thresholds"])

    def test_cluster_method_by_size(self):
        small = b411.cluster_plan(5000, 20000, "")["method"]
        big = b411.cluster_plan(50000, 20000, "")["method"]
        self.assertEqual(small, "louvain")
        self.assertEqual(big, "leiden")

    def test_annotation_reports_missing_clusters(self):
        out = b411.annotation_plan(5, [{"marker": "CD3D", "cluster": 0}])
        self.assertEqual(out["missing_clusters"], [1, 2, 3, 4])


class ProteinTests(unittest.TestCase):
    def test_structure_memory_grows_quadratically(self):
        short = b411.structure_plan(200, "", True)["estimated_ram_gb"]
        long = b411.structure_plan(800, "", True)["estimated_ram_gb"]
        self.assertGreater(long, short * 4)

    def test_long_sequence_needs_chunking(self):
        out = b411.structure_plan(2000, "", True)
        self.assertTrue(any("chunk" in w for w in out["warnings"]))

    def test_no_gpu_is_flagged(self):
        out = b411.structure_plan(600, "", False)
        self.assertTrue(any("GPU" in w for w in out["warnings"]))

    def test_screening_mode_by_ligand_count(self):
        big = b411.affinity_plan(10000, 300, "")["mode"]
        small = b411.affinity_plan(100, 300, "")["mode"]
        self.assertEqual(big, "molecular docking")
        self.assertEqual(small, "co-folding")

    def test_design_hours_scale_with_designs(self):
        one = b411.design_plan(120, 10, "")["estimated_hours"]
        ten = b411.design_plan(120, 100, "")["estimated_hours"]
        self.assertGreater(ten, one * 5)

    def test_model_windowing(self):
        out = b411.sequence_model_plan("esm2", 2044, "embed")
        self.assertEqual(out["windows"], 2)

    def test_unknown_model_rejected(self):
        out = b411.sequence_model_plan("nope", 100, "embed")
        self.assertFalse(out["ok"])

    def test_dnabert_max_length(self):
        out = b411.sequence_model_plan("dnabert2", 1024, "embed")
        self.assertTrue(out["warnings"])


class VisionTests(unittest.TestCase):
    def test_model_choice_by_dataset_size(self):
        small = b411.detection_plan(1000, 10, 640, "")["model"]
        big = b411.detection_plan(10000, 10, 640, "")["model"]
        self.assertEqual(small, "yolox")
        self.assertEqual(big, "rt-detr")

    def test_detection_memory_scales_with_resolution(self):
        low = b411.detection_plan(1000, 10, 320, "")["estimated_gpu_gb"]
        high = b411.detection_plan(1000, 10, 1280, "")["estimated_gpu_gb"]
        self.assertGreater(high, low)

    def test_tiny_dataset_warns(self):
        out = b411.detection_plan(500, 5, 640, "")
        self.assertTrue(out["warnings"])

    def test_segmentation_uses_more_memory_than_detection(self):
        seg = b411.segmentation_plan(1000, 10, 512, "")["estimated_gpu_gb"]
        det = b411.detection_plan(1000, 10, 512, "")["estimated_gpu_gb"]
        self.assertGreater(seg, det)

    def test_pose_metrics_present(self):
        out = b411.pose_plan(1000, 17, "")
        self.assertTrue(out["metrics"])

    def test_multilingual_ocr_lower_accuracy(self):
        mono = b411.ocr_plan(100, ["en"], "")["estimated_accuracy"]
        multi = b411.ocr_plan(100, ["en", "ur"], "")["estimated_accuracy"]
        self.assertLess(multi, mono)

    def test_imbalance_augmentation_warns(self):
        out = b411.augmentation_plan(5000, 10, 8.0)
        self.assertTrue(out["warnings"])

    def test_small_per_class_warns(self):
        out = b411.augmentation_plan(500, 10, 1.0)
        self.assertTrue(out["warnings"])


if __name__ == "__main__":
    unittest.main()
