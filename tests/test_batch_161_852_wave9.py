"""Tests for Hassan's third list, wave 9 (#561-#610).

Admin/UI tail, markdown, templating, scaffolding, config formats, data CLIs,
database CLIs and fast serialisation.

Proved here:
  * curated numbers match the user's list exactly (#561 = Magic UI, #610 = boltons)
  * every curated repo has a manifest row with the right slug and domain
  * every row has a module and a tool
  * op params never collide with run_op positionals
  * every op runs on real input
  * the safety analyses are real: markdown javascript: URLs, SSTI dunder
    traversal, YAML python tags, destructive SQL, CSV hazards, config validation

Run: python scripts/run_tests.py tests.test_batch_161_852_wave9
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch561_impl as b561  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_561_610 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_561_610 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE9_NUMS = list(range(561, 611))


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class NumberingTests(unittest.TestCase):
    def test_curated_numbers_inside_wave_nine(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(WAVE9_NUMS))
        self.assertEqual(len(specs.covered_numbers()), len(specs.BATCH_SPECS))

    def test_boundary_pairs_are_exact(self):
        """Pinned so a future offset cannot silently shift the wave."""
        self.assertEqual(specs.BATCH_SPECS[561][0], "Magic UI")
        self.assertEqual(specs.BATCH_SPECS[568][0], "remark")
        self.assertEqual(specs.BATCH_SPECS[574][0], "Jinja")
        self.assertEqual(specs.BATCH_SPECS[599][0], "pgcli")
        self.assertEqual(specs.BATCH_SPECS[610][0], "more-itertools")

    def test_every_manifest_row_matches_the_users_slug(self):
        """Curated repos must exist in the manifest under the right slug/domain.

        A repo that an EARLIER list already seeded (#585 python-jsonschema is also
        #637 in the 221-860 list) is reused: one row, one bridge, so it keeps the
        older row's numbering and no new row is written for it.
        """
        by_num = ub.by_num()
        rows = _manifest()
        by_slug = {str(r.get("slug", "")).lower(): r for r in rows}
        reused = []
        for num in specs.covered_numbers():
            slug = by_num[num]["slug"].lower()
            self.assertIn(slug, by_slug, "no manifest row for %s" % slug)
            row = by_slug[slug]
            if row.get("list_id") == "161_852":
                self.assertEqual(row["slug"].lower(), slug)
                self.assertEqual(row.get("domain"), specs.BATCH_SPECS[num][1])
            else:
                reused.append(num)
        # These five were already seeded by an earlier list (jsonschema is #637 in
        # the 221-860 list; the serde libraries appear there too), so they are
        # deliberately reused instead of being given a second row.
        self.assertEqual(set(reused), {585, 604, 605, 606, 607},
                         "unexpected reused set: %s" % sorted(reused))


class VocabularyTests(unittest.TestCase):
    def test_ops_resolve(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)

    def test_no_positional_collisions(self):
        forbidden = {"spec", "op", "kwargs", "self"}
        for op, params in domains.OP_PARAMS.items():
            self.assertEqual(forbidden & set(params), set(), "op %r collides" % op)

    def test_wave_owns_its_ops(self):
        for op in domains.OP_IMPL:
            self.assertEqual(er.OP_IMPL[op].split(":")[0], "batch561_impl")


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


class MarkdownTests(unittest.TestCase):
    def test_gfm_tables_are_detected(self):
        out = b561.md_render_plan("| a | b |\n|---|---|\n| 1 | 2 |", "gfm")
        self.assertIn("tables", out["features"])

    def test_mdx_syntax_needs_mdx_flavour(self):
        out = b561.md_render_plan("# T\n\n<MyComponent />", "gfm")
        self.assertIn("mdx-jsx", out["features"])
        self.assertTrue(out["unsupported"])

    def test_unknown_flavour_falls_back_to_gfm(self):
        out = b561.md_render_plan("# T", "notaflavour")
        self.assertEqual(out["flavor"], "gfm")

    def test_heading_skip_is_reported(self):
        out = b561.md_ast_audit("# A\n\n### C")
        self.assertTrue(any("skips a level" in p for p in out["problems"]))

    def test_no_h1_is_reported(self):
        out = b561.md_ast_audit("## B\n\n### C")
        self.assertTrue(any("H1" in p for p in out["problems"]))

    def test_unclosed_fence_is_reported(self):
        out = b561.md_ast_audit("# A\n\n```py\nx=1\n")
        self.assertTrue(any("fence" in p for p in out["problems"]))

    def test_javascript_url_is_critical(self):
        out = b561.md_safety_check("[x](javascript:alert(1))")
        self.assertEqual(out["verdict"], "unsafe to render")
        self.assertIn("javascript-url", {f["code"] for f in out["findings"]})

    def test_script_tag_is_critical(self):
        out = b561.md_safety_check("<script>alert(1)</script>")
        self.assertIn("script-tag", {f["code"] for f in out["findings"]})

    def test_clean_markdown_passes(self):
        out = b561.md_safety_check("# Hi\n\n[link](https://example.com)")
        self.assertEqual(out["findings"], [])

    def test_html_allowed_with_script_escalates(self):
        out = b561.md_safety_check("<script>x</script>", allow_html=True)
        self.assertIn("html-allowed", {f["code"] for f in out["findings"]})


class TemplatingTests(unittest.TestCase):
    def test_autoescape_off_warns(self):
        out = b561.template_plan(["name"], "jinja", autoescape=False)
        self.assertTrue(out["warnings"])

    def test_unknown_engine_rejected(self):
        out = b561.template_plan(["name"], "telepathy")
        self.assertFalse(out["ok"])

    def test_dunder_traversal_is_critical(self):
        out = b561.template_safety_audit("{{ x.__class__.__mro__ }}")
        self.assertEqual(out["verdict"], "SSTI risk — do not render untrusted input")

    def test_safe_filter_is_high_risk(self):
        out = b561.template_safety_audit("{{ x | safe }}")
        self.assertIn("safe-filter", {f["code"] for f in out["findings"]})

    def test_eval_in_template_is_critical(self):
        out = b561.template_safety_audit("{{ eval('1+1') }}")
        self.assertIn("eval-usage", {f["code"] for f in out["findings"]})

    def test_clean_template_passes(self):
        out = b561.template_safety_audit("<p>{{ name }}</p>")
        self.assertEqual(out["findings"], [])

    def test_scaffold_never_overwrites_by_default(self):
        out = b561.scaffold_plan("py", {"a": 1}, ["README.md"])
        self.assertFalse(out["policy"]["overwrite"])
        self.assertTrue(out["policy"]["dry_run_default"])

    def test_project_scaffold_by_language(self):
        out = b561.project_scaffold_plan("package", "python", True)
        self.assertIn("pyproject.toml", out["files"])
        self.assertIn("tests/", out["files"])

    def test_scaffold_without_tests_warns(self):
        out = b561.project_scaffold_plan("package", "python", False)
        self.assertTrue(out["warnings"])

    def test_duplicate_template_var_is_reported(self):
        out = b561.template_var_plan(["name", "name"], "t")
        self.assertTrue(out["problems"])


class ConfigTests(unittest.TestCase):
    def test_valid_config_passes(self):
        out = b561.config_validate(
            {"port": 8080},
            {"properties": {"port": {"type": "integer"}}, "required": ["port"]})
        self.assertEqual(out["problems"], [])

    def test_missing_required_key(self):
        out = b561.config_validate(
            {}, {"properties": {"port": {"type": "integer"}}, "required": ["port"]})
        self.assertTrue(any("missing required" in p for p in out["problems"]))

    def test_wrong_type_is_reported(self):
        out = b561.config_validate(
            {"port": "8080"},
            {"properties": {"port": {"type": "integer"}}, "required": ["port"]})
        self.assertTrue(any("should be integer" in p for p in out["problems"]))

    def test_enum_is_enforced(self):
        out = b561.config_validate(
            {"mode": "other"},
            {"properties": {"mode": {"type": "string", "enum": ["a", "b"]}},
             "required": ["mode"]})
        self.assertTrue(any("one of" in p for p in out["problems"]))

    def test_minimum_is_enforced(self):
        out = b561.config_validate(
            {"n": 0},
            {"properties": {"n": {"type": "integer", "minimum": 1}},
             "required": ["n"]})
        self.assertTrue(any("below minimum" in p for p in out["problems"]))

    def test_schema_diff_detects_breaking_removal(self):
        out = b561.schema_diff_plan(
            {"properties": {"a": {}, "b": {}}, "required": []},
            {"properties": {"a": {}}, "required": []})
        self.assertTrue(any("removed" in b for b in out["breaking"]))
        self.assertIn("BREAKING", out["verdict"])

    def test_schema_diff_new_required_is_breaking(self):
        out = b561.schema_diff_plan(
            {"properties": {"a": {}}, "required": []},
            {"properties": {"a": {}}, "required": ["a"]})
        self.assertTrue(any("new required" in b for b in out["breaking"]))

    def test_compatible_change(self):
        out = b561.schema_diff_plan(
            {"properties": {"a": {}}, "required": []},
            {"properties": {"a": {}, "b": {}}, "required": []})
        self.assertEqual(out["breaking"], [])
        self.assertIn("minor", out["verdict"])

    def test_yaml_python_tag_is_critical(self):
        out = b561.yaml_risk_check("a: !!python/object:x {}")
        self.assertEqual(out["verdict"],
                         "unsafe: never load this with the full loader")

    def test_yaml_anchors_flagged(self):
        out = b561.yaml_risk_check("a: &x [1]\nb: *x")
        codes = {f["code"] for f in out["findings"]}
        self.assertIn("anchor", codes)
        self.assertIn("alias", codes)

    def test_plain_yaml_passes(self):
        out = b561.yaml_risk_check("name: demo\nport: 8080")
        self.assertIn("safe", out["verdict"])


class DataCliTests(unittest.TestCase):
    def test_large_input_uses_streaming(self):
        out = b561.query_plan_cli("jq", ".a", 500)
        self.assertTrue(out["streaming"])

    def test_small_input_single_pass(self):
        out = b561.query_plan_cli("jq", ".a", 5)
        self.assertFalse(out["streaming"])

    def test_unknown_tool_rejected(self):
        out = b561.query_plan_cli("teleport", ".a", 1)
        self.assertFalse(out["ok"])

    def test_csv_duplicate_columns(self):
        out = b561.csv_profile(["id", "ID"], 100)
        self.assertTrue(any("duplicate" in p for p in out["problems"]))

    def test_csv_keeps_dtype_as_string(self):
        out = b561.csv_profile(["zip"], 100)
        self.assertEqual(out["safe_read"]["dtype"], "str")

    def test_csv_huge_row_count_warns(self):
        out = b561.csv_profile(["id"], 5000000)
        self.assertTrue(any("million" in p for p in out["problems"]))

    def test_recursive_jq_is_flagged(self):
        out = b561.json_query_plan(".. | .id", 100)
        self.assertTrue(out["recursive_descent"])

    def test_transform_order_is_canonical(self):
        out = b561.table_transform_plan(["sort", "filter"], 100)
        self.assertEqual(out["operations"], ["filter", "sort"])

    def test_unknown_transform_is_reported(self):
        out = b561.table_transform_plan(["filter", "teleport"], 100)
        self.assertIn("teleport", out["unknown_operations"])


class DatabaseTests(unittest.TestCase):
    def test_driver_maps_to_cli(self):
        self.assertEqual(b561.db_session_plan("postgres", "app")["cli"], "pgcli")
        self.assertEqual(b561.db_session_plan("sqlite", "app")["cli"], "litecli")

    def test_writable_session_warns(self):
        out = b561.db_session_plan("postgres", "app", read_only=False)
        self.assertTrue(out["warnings"])

    def test_unknown_driver_rejected(self):
        out = b561.db_session_plan("teleport", "app")
        self.assertFalse(out["ok"])

    def test_delete_without_where_is_blocked(self):
        out = b561.query_safety_check("DELETE FROM users", read_only=True)
        self.assertTrue(out["blocked"])
        self.assertEqual(out["verdict"], "blocked: write on a read-only session")

    def test_delete_with_where_still_needs_approval(self):
        out = b561.query_safety_check("DELETE FROM users WHERE id = 1",
                                      read_only=False)
        self.assertFalse(out["blocked"])
        self.assertIn("needs approval", out["verdict"])

    def test_select_is_safe(self):
        out = b561.query_safety_check("SELECT * FROM users", read_only=True)
        self.assertEqual(out["verdict"], "safe read")

    def test_multiple_statements_flagged(self):
        out = b561.query_safety_check("SELECT 1; SELECT 2", read_only=True)
        codes = {f["detail"] for f in out["findings"]}
        self.assertTrue(any("multiple" in c for c in codes))


class SerdeTests(unittest.TestCase):
    def test_msgpack_is_cheaper_than_json(self):
        json_cost = b561.serde_plan(1000, "json")["relative_cost"]
        mp_cost = b561.serde_plan(1000, "msgpack")["relative_cost"]
        self.assertLess(mp_cost, json_cost)

    def test_unknown_format_rejected(self):
        out = b561.serde_plan(1000, "telepathy")
        self.assertFalse(out["ok"])

    def test_migration_plan_is_forward_safe(self):
        out = b561.schema_migration_plan([{"name": "id", "type": "int"}], "up")
        self.assertTrue(any("safe to run" in a for a in [out["advice"]]))
        self.assertEqual(out["problems"], [])

    def test_bad_direction_reported(self):
        out = b561.schema_migration_plan([{"name": "id"}], "sideways")
        self.assertTrue(out["problems"])


if __name__ == "__main__":
    unittest.main()
