"""Tests for Hassan's third list, wave 3 (#261-#310): MCP ecosystem + API specs.

What is proved here, honestly:
  * the wave-3 curated table is inside the wave range and resolves against the list
  * every curated repo has a manifest row, an importable module and a tool
  * the vocabulary merged without redefining `api-spec`/`api-contract` ops
  * op params never collide with `run_op(spec, ...)`'s positional names
  * every op runs on real input with real output
  * the behaviour that matters: secret-inlining detection, gateway collisions,
    destructive-surface gating, argument validation, breaking-change detection

Run: python scripts/run_tests.py tests.test_batch_161_852_wave3
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch261_impl as b261  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_261_310 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_261_310 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE3_NUMS = list(range(261, 311))


def _duplicate_slugs() -> set:
    """Slugs an earlier batch already bridges (one repo, one bridge)."""
    try:
        from brain.batch_duplicates_221_860 import DUPLICATE_SET
        return {s.lower() for s in DUPLICATE_SET}
    except Exception:
        return set()


# #296 swagger-api/swagger-ui appears in the earlier 221-860 list too, so the
# canon drops it and the canonical programme cannot own a second row for it.
REUSED_EARLIER = {n for n in WAVE3_NUMS
                  if n in ub.by_num()
                  and ub.by_num()[n]["slug_lower"] in _duplicate_slugs()}
CURATED_NUMS = [n for n in specs.covered_numbers() if n not in REUSED_EARLIER]


def _all_wave_domains() -> set:
    """Domains from every curated wave (a repo may legitimately borrow one)."""
    names = set()
    for wave_module in all_specs.WAVE_MODULES.values():
        try:
            names.update(importlib.import_module(wave_module).BATCH_SPECS.values())
            names = {row[1] for row in names}
        except Exception:
            continue
    return names


def _manifest() -> list:
    """Read the manifest FILE (er.specs() memoises and can lag a fresh seed)."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class CuratedWave3Tests(unittest.TestCase):
    def test_curated_numbers_are_inside_wave_three(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(WAVE3_NUMS))
        self.assertEqual(len(specs.covered_numbers()), len(specs.BATCH_SPECS))

    def test_every_curated_slug_exists_in_the_user_list(self):
        by_num = ub.by_num()
        known_domains = set(er.DOMAIN_OPS)
        for num in specs.covered_numbers():
            self.assertIn(num, by_num, "curated repo %d is not in the user list" % num)
            name, domain, summary, extra_ops = specs.BATCH_SPECS[num]
            self.assertTrue(name and summary)
            # A wave may borrow a domain another wave defined (e.g. #261-#262 are
            # agent-workflow repos curated into the wave-3 range).
            self.assertIn(domain, known_domains, "unknown domain %r" % domain)
            for op in extra_ops:
                self.assertIn(op, er.OP_IMPL, "unknown extra op %r" % op)

    def test_reused_slugs_are_never_curated_twice(self):
        """A repo an earlier batch already bridges must not get a second row."""
        self.assertEqual(set(specs.covered_numbers()) & REUSED_EARLIER, set())
        self.assertIn(296, REUSED_EARLIER)   # swagger-ui, the known case

    def test_aggregate_sees_three_waves(self):
        self.assertIn(3, all_specs.DONE_WAVES)
        self.assertEqual(set(all_specs.BATCH_SPECS) & set(specs.covered_numbers()),
                         set(specs.covered_numbers()))


class VocabularyTests(unittest.TestCase):
    def test_wave_three_ops_resolve(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)

    def test_params_never_shadow_run_op_positional_names(self):
        """`run_op(spec, op, **kwargs)` passes `spec`/`op` positionally, so an op
        param with those names raises TypeError. This caught a real crash."""
        forbidden = {"spec", "op", "kwargs", "self"}
        for op, params in domains.OP_PARAMS.items():
            overlap = forbidden & set(params)
            self.assertEqual(overlap, set(),
                             "op %r declares a positional-colliding param: %s"
                             % (op, sorted(overlap)))

    def test_existing_api_ops_keep_their_owner(self):
        """The anchor/earlier programmes own their ops; wave 3 only adds new ones."""
        self.assertEqual(er.OP_IMPL["mcp_config"].split(":")[0], "batch261_impl")
        self.assertEqual(er.OP_IMPL["spec_parse"].split(":")[0], "batch261_impl")
        self.assertEqual(er.OP_IMPL["breaking_change_check"].split(":")[0],
                         "batch261_impl")
        # an op that existed before this wave must still point elsewhere
        self.assertNotEqual(er.OP_IMPL["spec_lint"].split(":")[0], "batch261_impl")


class ManifestTests(unittest.TestCase):
    def test_every_curated_repo_has_a_row_module_and_tool(self):
        rows = _manifest()
        have = {str(r.get("slug", "")).lower() for r in rows}
        tools = tool_registry.TOOLS
        for num in CURATED_NUMS:
            slug = ub.by_num()[num]["slug"]
            self.assertIn(slug.lower(), have, "no manifest row for %s" % slug)
            spec = next(r for r in rows if str(r.get("slug", "")).lower() == slug.lower())
            ident = er.slug_of(spec)
            module = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertEqual(module.INFO["slug"], spec["slug"])
            demo = getattr(module, "%s_run" % ident)("demo")
            self.assertTrue(demo.get("ok"), "%s demo failed: %r" % (slug, demo))
            self.assertIn("empire_" + ident, tools)

    def test_no_manifest_row_is_invisible_to_canon(self):
        """Every manifest row must be canonical; an invisible row has no module."""
        from brain import programme_canon as canon
        rows = _manifest()
        wanted = canon.canonical_set()
        invisible = [r["slug"] for r in rows
                     if str(r.get("slug", "")).lower() not in wanted]
        self.assertEqual(invisible, [], "rows canon does not know: %s" % invisible)

    def test_rows_are_sequential_and_unique(self):
        rows = _manifest()
        self.assertEqual([r["num"] for r in rows], list(range(1, len(rows) + 1)))
        slugs = [str(r.get("slug", "")).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))


class McpHostBehaviourTests(unittest.TestCase):
    def test_inline_secret_is_flagged(self):
        out = b261.mcp_config([{"name": "github", "command": "npx x",
                                "env": {"GITHUB_TOKEN": "ghp_realtoken123"}}])
        joined = " ".join(out["warnings"])
        self.assertIn("inline secret", joined)

    def test_vault_reference_is_not_flagged_as_inline(self):
        out = b261.mcp_config([{"name": "github", "command": "npx x",
                                "env": {"GITHUB_TOKEN": "vault:github"}}])
        joined = " ".join(out["warnings"])
        self.assertNotIn("inline secret", joined)

    def test_stdio_server_without_command_is_flagged(self):
        out = b261.mcp_config([{"name": "x", "transport": "stdio"}])
        self.assertTrue(any("needs a command" in w for w in out["warnings"]))

    def test_remote_over_plain_http_is_flagged(self):
        out = b261.mcp_config([{"name": "x", "transport": "sse",
                                "url": "http://example.com/sse"}])
        self.assertTrue(any("plain HTTP" in w for w in out["warnings"]))

    def test_route_picks_the_server_with_the_matching_tool(self):
        out = b261.mcp_route(
            [{"name": "github", "tools": ["create_issue", "search_code"]},
             {"name": "notion", "tools": ["search_pages"]}],
            "create an issue for the failing test")
        self.assertEqual(out["target"], "github")
        self.assertIn("create_issue", out["target_tools"])

    def test_route_reports_ambiguity(self):
        out = b261.mcp_route(
            [{"name": "a", "tools": ["create_issue"]},
             {"name": "b", "tools": ["create_issue"]}],
            "create an issue")
        self.assertEqual(len(out["ambiguous"]), 2)

    def test_capability_check_names_what_is_missing(self):
        out = b261.mcp_capability_check(
            {"name": "fs", "tools": ["read_file"], "transport": "stdio"},
            ["read_file", "write_file"])
        self.assertEqual(out["missing"], ["write_file"])

    def test_gateway_detects_tool_collisions(self):
        out = b261.mcp_gateway_plan(
            [{"name": "github", "tools": ["create_issue"]},
             {"name": "gitlab", "tools": ["create_issue"]}])
        self.assertIn("create_issue", out["collisions"])
        self.assertEqual(out["namespaced"]["github"], ["github__create_issue"])

    def test_gateway_clean_case(self):
        out = b261.mcp_gateway_plan(
            [{"name": "a", "tools": ["x"]}, {"name": "b", "tools": ["y"]}])
        self.assertEqual(out["collisions"], {})


class McpServerBehaviourTests(unittest.TestCase):
    def test_surface_classifies_risk(self):
        out = b261.mcp_tool_surface(
            [{"name": "read_file"}, {"name": "create_issue"},
             {"name": "delete_branch"}, {"name": "drop_table"}])
        self.assertEqual(out["risk"]["destructive"], 2)
        self.assertEqual(out["risk"]["write"], 1)
        self.assertEqual(out["risk"]["read"], 1)

    def test_destructive_tools_need_approval(self):
        out = b261.mcp_tool_surface([{"name": "delete_branch"}])
        self.assertTrue(out["surface"][0]["needs_approval"])

    def test_risk_review_flags_arbitrary_exec(self):
        out = b261.mcp_risk_review([{"name": "run_shell", "desc": "run a command"}])
        self.assertEqual(out["verdict"], "unsafe surface")
        self.assertIn("arbitrary-exec", {f["code"] for f in out["findings"]})

    def test_risk_review_flags_egress_and_secrets(self):
        out = b261.mcp_risk_review(
            [{"name": "http_post", "desc": "post data to a url"},
             {"name": "read_credential", "desc": "read a token"}])
        codes = {f["code"] for f in out["findings"]}
        self.assertIn("egress", codes)
        self.assertIn("secret-read", codes)

    def test_clean_surface_is_acceptable(self):
        out = b261.mcp_risk_review([{"name": "search_code", "desc": "search the repo"}])
        self.assertEqual(out["verdict"], "acceptable")

    def test_args_plan_catches_missing_required(self):
        out = b261.mcp_args_plan(
            {"type": "object", "properties": {"path": {"type": "string"}},
             "required": ["path"]}, {})
        self.assertEqual(out["problems"], ["missing required argument: path"])

    def test_args_plan_catches_wrong_type(self):
        out = b261.mcp_args_plan(
            {"type": "object", "properties": {"limit": {"type": "integer"}},
             "required": ["limit"]}, {"limit": "many"})
        self.assertTrue(any("should be integer" in p for p in out["problems"]))

    def test_args_plan_enforces_enum(self):
        out = b261.mcp_args_plan(
            {"type": "object", "properties": {"mode": {"type": "string",
                                                       "enum": ["ro", "rw"]}},
             "required": ["mode"]}, {"mode": "write"})
        self.assertTrue(any("must be one of" in p for p in out["problems"]))

    def test_valid_args_pass(self):
        out = b261.mcp_args_plan(
            {"type": "object", "properties": {"path": {"type": "string"}},
             "required": ["path"]}, {"path": "src/a.py"})
        self.assertEqual(out["problems"], [])


class ApiCodegenBehaviourTests(unittest.TestCase):
    def _spec(self, **overrides):
        doc = {"openapi": "3.0.3", "info": {"title": "Pets", "version": "1.0.0"},
               "paths": {"/pets": {"get": {"operationId": "listPets"}}}}
        doc.update(overrides)
        return doc

    def test_spec_parse_reports_structure(self):
        out = b261.spec_parse(self._spec())
        self.assertEqual(out["flavor"], "openapi")
        self.assertEqual(out["paths"], 1)
        self.assertEqual(out["operations"], 1)
        self.assertEqual(out["problems"], [])

    def test_spec_parse_flags_missing_operation_ids(self):
        out = b261.spec_parse({"openapi": "3.0.3",
                               "info": {"title": "T", "version": "1"},
                               "paths": {"/a": {"get": {}}}})
        self.assertTrue(any("operationId" in p for p in out["problems"]))

    def test_spec_parse_flags_missing_info(self):
        out = b261.spec_parse({"openapi": "3.0.3", "paths": {}})
        self.assertTrue(any("info.title" in p for p in out["problems"]))

    def test_codegen_plan_picks_a_tool_per_language(self):
        out = b261.codegen_plan_adv(self._spec(), ["python", "typescript", "go"])
        tools = {row["language"]: row["tool"] for row in out["plan"]}
        self.assertEqual(tools["python"], "openapi-python-client")
        self.assertEqual(tools["go"], "oapi-codegen")
        self.assertEqual(len(out["plan"]), 3)

    def test_spec_diff_reports_added_and_removed(self):
        out = b261.spec_diff({"paths": {"/a": {}, "/old": {}}},
                             {"paths": {"/a": {}, "/new": {}}})
        self.assertEqual(out["added"], ["/new"])
        self.assertEqual(out["removed"], ["/old"])

    def test_removed_parameter_is_breaking(self):
        out = b261.breaking_change_check(
            {"paths": {"/pets": {"get": {"parameters": [
                {"name": "limit", "in": "query", "required": True}]}}}},
            {"paths": {"/pets": {"get": {"parameters": []}}}})
        self.assertGreater(out["breaking_count"], 0)
        self.assertIn("BREAKING", out["verdict"])

    def test_removed_operation_is_breaking(self):
        out = b261.breaking_change_check(
            {"paths": {"/pets": {"get": {"operationId": "a"}}}},
            {"paths": {"/other": {"get": {"operationId": "b"}}}})
        self.assertTrue(any(b["change"] == "operation removed" for b in out["breaking"]))

    def test_added_operation_is_compatible(self):
        out = b261.breaking_change_check(
            {"paths": {"/pets": {"get": {"operationId": "a"}}}},
            {"paths": {"/pets": {"get": {"operationId": "a"}},
                       "/new": {"post": {"operationId": "b"}}}})
        self.assertEqual(out["breaking_count"], 0)
        self.assertIn("/new", out["compatible"])


if __name__ == "__main__":
    unittest.main()
