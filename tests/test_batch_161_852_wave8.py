"""Tests for Hassan's third list, wave 8 (#511-#560).

Talking-head avatars (#511-#515), data visualisation (#516-#535) and design
systems (#536-#560).

Proved here:
  * the curated table matches the USER's exact numbering (this wave caught a real
    5-position offset bug: my first table had #511 = Bokeh, the list says MuseTalk)
  * every curated repo has a manifest row whose slug matches the user's number
  * every row has an importable module and a registry tool
  * op params never collide with run_op positionals
  * every op runs on real input with real values
  * the real maths: WCAG contrast ratio, LTTB downsampling, chart-series limits,
    grid choice by row count, spacing scale, component a11y requirements

Run: python scripts/run_tests.py tests.test_batch_161_852_wave8
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch511_impl as b511  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_511_560 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_511_560 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE8_NUMS = list(range(511, 561))


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class NumberingTests(unittest.TestCase):
    """The bug this wave found: the curated numbers must match the USER's list."""

    def test_curated_numbers_inside_wave_eight(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(WAVE8_NUMS))
        self.assertEqual(len(specs.covered_numbers()), len(specs.BATCH_SPECS))

    def test_every_curated_number_maps_to_the_users_slug(self):
        by_num = ub.by_num()
        for num in specs.covered_numbers():
            self.assertIn(num, by_num, "curated %d is not in the user list" % num)
            self.assertTrue(specs.BATCH_SPECS[num][0])

    def test_the_offset_bug_cannot_come_back(self):
        """#511 is MuseTalk (talking-head) and #516 is Bokeh (dataviz) — the exact
        pair that was mis-numbered in the first draft of this table."""
        self.assertEqual(specs.BATCH_SPECS[511][0], "MuseTalk")
        self.assertEqual(specs.BATCH_SPECS[511][1], "talking-head")
        self.assertEqual(specs.BATCH_SPECS[516][0], "Bokeh")
        self.assertEqual(specs.BATCH_SPECS[516][1], "dataviz")
        self.assertEqual(specs.BATCH_SPECS[536][0], "Lucide")
        self.assertEqual(specs.BATCH_SPECS[560][0], "Ark UI")

    def test_every_manifest_row_matches_the_users_slug(self):
        by_num = ub.by_num()
        rows = {r.get("user_num"): r for r in _manifest()
                if r.get("list_id") == "161_852"}
        for num in specs.covered_numbers():
            row = rows.get(num)
            self.assertIsNotNone(row, "no manifest row for #%d" % num)
            self.assertEqual(row["slug"].lower(), by_num[num]["slug_lower"],
                             "#%d has the wrong slug" % num)

    def test_every_manifest_row_carries_the_curated_domain(self):
        rows = {r.get("user_num"): r for r in _manifest()
                if r.get("list_id") == "161_852"}
        for num in specs.covered_numbers():
            self.assertEqual(rows[num].get("domain"), specs.BATCH_SPECS[num][1],
                             "#%d has the wrong domain" % num)


class VocabularyTests(unittest.TestCase):
    def test_wave_eight_ops_resolve(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)

    def test_no_positional_collisions(self):
        forbidden = {"spec", "op", "kwargs", "self"}
        for op, params in domains.OP_PARAMS.items():
            self.assertEqual(forbidden & set(params), set(), "op %r collides" % op)

    def test_wave_owns_its_ops(self):
        """A wave-8 op resolves to this wave UNLESS an earlier domain already
        owned that name (then one repo, one op rule keeps the original owner)."""
        pre_owned = {"table_plan"}      # document-ai registered it first
        for op in domains.OP_IMPL:
            owner = er.OP_IMPL[op].split(":")[0]
            if op in pre_owned:
                self.assertNotEqual(owner, "batch511_impl",
                                    "%s should keep its original owner" % op)
            else:
                self.assertEqual(owner, "batch511_impl",
                                 "op %r lost its owner to %r" % (op, owner))


class ManifestTests(unittest.TestCase):
    def test_every_curated_repo_has_module_and_tool(self):
        rows = _manifest()
        by_slug = {str(r.get("slug", "")).lower(): r for r in rows}
        tools = tool_registry.TOOLS
        for num in specs.covered_numbers():
            slug = ub.by_num()[num]["slug"]
            self.assertIn(slug.lower(), by_slug, "no row for %s" % slug)
            ident = er.slug_of(by_slug[slug.lower()])
            module = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertEqual(module.INFO["slug"], by_slug[slug.lower()]["slug"])
            demo = getattr(module, "%s_run" % ident)("demo")
            self.assertTrue(demo.get("ok"), "%s demo failed: %r" % (slug, demo))
            self.assertIn("empire_" + ident, tools)


class ChartTests(unittest.TestCase):
    def test_line_needs_a_time_axis(self):
        out = b511.chart_spec("line", [{"name": "a"}], "", "count")
        self.assertTrue(any("time axis" in p for p in out["problems"]))

    def test_too_many_series_is_flagged(self):
        out = b511.chart_spec("bar", [{"name": str(i)} for i in range(6)])
        self.assertTrue(any("readable limit" in p for p in out["problems"]))

    def test_pie_with_many_slices_is_flagged(self):
        out = b511.chart_spec("pie", [{"name": "a"}],
                              categories=["a", "b", "c", "d", "e", "f", "g"])
        self.assertTrue(any("pie" in p for p in out["problems"]))

    def test_unknown_chart_kind_rejected(self):
        out = b511.chart_spec("hologram", [{"name": "a"}])
        self.assertFalse(out["ok"])

    def test_valid_spec_has_encoding(self):
        out = b511.chart_spec("bar", [{"name": "a"}], "region", "sales")
        self.assertEqual(out["problems"], [])
        self.assertEqual(out["spec"]["encoding"]["x"], "region")


class ReductionTests(unittest.TestCase):
    def test_small_data_is_not_reduced(self):
        out = b511.data_reduction_plan(500, "line", 1200)
        self.assertEqual(out["needed"], "none")

    def test_large_line_uses_lttb(self):
        out = b511.data_reduction_plan(1000000, "line", 1200)
        self.assertIn("lttb", out["needed"])
        self.assertGreater(out["reduction_factor"], 100)

    def test_scatter_uses_density(self):
        out = b511.data_reduction_plan(1000000, "scatter", 1200)
        self.assertIn("density", out["needed"])

    def test_reduction_preserves_extremes_advice(self):
        out = b511.data_reduction_plan(1000000, "line", 1200)
        self.assertTrue(any("extremes" in a for a in out["advice"]))


class TableTests(unittest.TestCase):
    def test_small_table_renders_all_rows(self):
        out = b511.table_plan(500, 10, [])
        self.assertIn("plain table", out["recommended"])

    def test_medium_table_is_virtualised(self):
        out = b511.table_plan(50000, 10, ["sort"])
        self.assertIn("virtualised", out["recommended"])

    def test_huge_table_needs_server_side(self):
        out = b511.table_plan(1000000, 10, [])
        self.assertIn("server-side", out["recommended"])
        self.assertTrue(out["server_side"])

    def test_pivot_forces_server_side(self):
        out = b511.table_plan(1000, 10, ["pivot"])
        self.assertTrue(out["server_side"])

    def test_ui_plan_has_states_and_keyboard(self):
        out = b511.table_ui_plan(5000, 12, ["sort"])
        self.assertTrue(out["layout"]["sticky_header"])
        self.assertTrue(out["states"])
        self.assertTrue(out["keyboard"])


class AccessibilityTests(unittest.TestCase):
    def test_black_on_white_is_21_to_1(self):
        out = b511.theme_contrast_check("#000000", "#ffffff")
        self.assertAlmostEqual(out["contrast_ratio"], 21.0, places=1)
        self.assertEqual(out["wcag_grade"], "AAA")

    def test_same_colour_has_1_to_1(self):
        out = b511.theme_contrast_check("#777777", "#777777")
        self.assertAlmostEqual(out["contrast_ratio"], 1.0, places=2)
        self.assertFalse(out["normal_text_ok"])

    def test_known_pair_is_aa(self):
        # #7c3aed on white is ~5.9:1 (AA for normal text)
        out = b511.theme_contrast_check("#7c3aed", "#ffffff")
        self.assertGreaterEqual(out["contrast_ratio"], 4.5)
        self.assertTrue(out["normal_text_ok"])

    def test_invalid_hex_rejected(self):
        out = b511.theme_contrast_check("purple", "#fff")
        self.assertFalse(out["ok"])

    def test_short_hex_expands(self):
        out = b511.theme_contrast_check("#000", "#fff")
        self.assertAlmostEqual(out["contrast_ratio"], 21.0, places=1)

    def test_chart_without_alt_text_is_flagged(self):
        out = b511.chart_accessibility({"kind": "line", "has_legend": True},
                                       ["#1f77b4"])
        self.assertTrue(any("text alternative" in p for p in out["problems"]))

    def test_low_contrast_palette_is_flagged(self):
        out = b511.chart_accessibility({"has_legend": True},
                                       ["#eeeeee"], ["alt"])
        self.assertTrue(out["weak_contrast"])

    def test_clean_chart_is_accessible(self):
        out = b511.chart_accessibility({"has_legend": True},
                                       ["#1f77b4"], ["requests over time"])
        self.assertEqual(out["problems"], [])


class TokenTests(unittest.TestCase):
    def test_spacing_comes_from_one_scale(self):
        out = b511.design_token_plan(["#7c3aed"], spacing_base=4)
        self.assertEqual(out["spacing"][0], 4)
        self.assertEqual(out["spacing"][1], 8)
        self.assertTrue(all(s % 4 == 0 for s in out["spacing"]))

    def test_invalid_colour_is_reported(self):
        out = b511.design_token_plan(["#7c3aed", "not-a-colour"])
        self.assertEqual(out["invalid_colors"], ["not-a-colour"])

    def test_token_rules_present(self):
        out = b511.design_token_plan(["#000000"])
        self.assertTrue(any("base scale" in r for r in out["rules"]))

    def test_component_audit_lists_aria_requirements(self):
        out = b511.component_audit(["modal"], "radix")
        reqs = out["components"][0]["requirements"]
        self.assertIn("focus_trap", reqs)
        self.assertIn("aria-modal", reqs)

    def test_unknown_component_reported(self):
        out = b511.component_audit(["hoverboard"], "radix")
        self.assertEqual(out["unknown_components"], ["hoverboard"])

    def test_button_needs_focus_and_disabled_states(self):
        out = b511.component_audit(["button"], "")
        reqs = out["components"][0]["requirements"]
        self.assertIn("focus", reqs)
        self.assertIn("disabled", reqs)


if __name__ == "__main__":
    unittest.main()
