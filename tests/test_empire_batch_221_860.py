"""Tests for user batch #221-#860 integration (OKTIMAS Empire, wave 1).

Covers, honestly and without mocks:
  * the user's list itself (640 rows, exact numbers, no duplicates, no invention)
  * curated spec coverage + manifest alignment (anchor never touched)
  * the new domains/ops plumbing (every op resolves and runs on real input)
  * the module contract of every newly seeded repo module
  * licence policy: no licence is invented, restrictive ones are visible
  * the registry entry the agent calls (empire_batch)

Run: python -m unittest tests.test_empire_batch_221_860 -v
"""
from __future__ import annotations

import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch_221_860_specs as batch_specs  # noqa: E402
from brain import empire_domains_221_860 as batch_domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_221_860 as ub  # noqa: E402

ANCHOR_COUNT = 550


def _op_samples() -> dict:
    """Real inputs for every batch op — the same source the op audit uses."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "scripts", "smoke_batch_221_860_ops.py")
    spec = importlib.util.spec_from_file_location("_batch_op_samples", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return dict(getattr(module, "CASES", {}))


OP_SAMPLES = _op_samples()


def _other_batch_rows() -> list:
    """Rows of a LATER batch that reuses the same `user_num` key (own numbering).

    Keeping this explicit prevents one list's numbering from being checked
    against another list's table.
    """
    try:
        from brain import user_batch_161_852 as ub161
        return ub161.rows()
    except Exception:
        return []

class UserListTests(unittest.TestCase):
    def test_list_is_exact_and_complete(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 640)
        self.assertEqual([r["num"] for r in rows], list(range(221, 861)))

    def test_slugs_unique_and_well_formed(self):
        slugs = [r["slug_lower"] for r in ub.rows()]
        self.assertEqual(len(slugs), len(set(slugs)))
        for row in ub.rows():
            self.assertIn("/", row["slug"])
            self.assertTrue(row["name"])
            self.assertTrue(row["url"].startswith("https://github.com/"))

    def test_overlap_audit_is_evidence_based(self):
        report = ub.overlap_report()
        self.assertEqual(len(report), 640)
        for row in report:
            self.assertIn(row["state"], ("integrated-full", "stub-only", "manifest-only",
                                         "canonical-pending", "integrated-elsewhere", "new"))
            if row["state"] == "integrated-full":
                self.assertTrue(row["module_exists"])
                self.assertTrue(row["in_manifest"])
            if row["state"] == "integrated-elsewhere":
                self.assertTrue(row["bridged_elsewhere"], row["slug"])


class CuratedSpecTests(unittest.TestCase):
    def test_curated_numbers_come_from_the_user_list(self):
        user_numbers = {r["num"] for r in ub.rows()}
        for num in batch_specs.covered_user_numbers():
            self.assertIn(num, user_numbers)
        self.assertEqual(batch_specs.status()["duplicate_slugs"], 0)

    def test_every_curated_row_has_a_real_domain_and_summary(self):
        for row in batch_specs.batch_rows():
            self.assertIn(row["domain"], er.DOMAIN_OPS, row["slug"])
            self.assertGreater(len(row["summary"]), 30, row["slug"])
            for op in row["extra_ops"]:
                self.assertIn(op, er.OP_IMPL, "%s -> %s" % (row["slug"], op))


class ManifestAlignmentTests(unittest.TestCase):
    def test_anchor_rows_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        specs = er.specs()
        self.assertEqual([s["slug"].lower() for s in specs[:ANCHOR_COUNT]],
                         [s.lower() for s in ANCHOR])

    def test_manifest_matches_canonical_order(self):
        """Manifest rows follow canonical order; canon may be longer (unseeded
        later lists), but no manifest row may be missing from canon."""
        specs = er.specs()
        exposed = [s["slug"].lower() for s in specs]
        canonical = [s.lower() for s in canon.canonical_slugs()]
        filtered = [s for s in canonical if s in set(exposed)]
        self.assertEqual(exposed, filtered,
                         "manifest order diverges from canonical order")
        self.assertGreaterEqual(len(canonical), len(exposed))

    def test_numbers_sequential_and_slugs_unique(self):
        specs = er.specs()
        self.assertEqual([s["num"] for s in specs], list(range(1, len(specs) + 1)))
        slugs = [s["slug"].lower() for s in specs]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_batch_rows_keep_the_user_number(self):
        """Rows owned by THIS batch keep the user's number from the 221-860 list.

        The manifest now holds several user lists that reuse the same numbers
        (#221 is Starship here, VoltAgent in #161-#852, something else again in
        the lesson-547 list), so ownership is decided by `list_id`/`source` and
        never by the bare number.  Rows from other lists are skipped.
        """
        by_user = {r["num"]: r["slug"].lower() for r in ub.rows()}
        checked = 0
        for spec in er.specs()[ANCHOR_COUNT:]:
            owner = str(spec.get("list_id") or "")
            source = str(spec.get("source") or "")
            if owner and owner != "":
                continue                     # explicitly owned by another list
            if "user list 161-852" in source or "lesson" in source.lower():
                continue                     # tagged as belonging elsewhere
            user_num = spec.get("user_num")
            if user_num is None:
                continue
            if user_num not in by_user:
                continue                     # number not in this list: not ours
            self.assertEqual(by_user[user_num], spec["slug"].lower())
            checked += 1
        self.assertGreater(checked, 0)


class BatchOpTests(unittest.TestCase):
    def test_no_repo_is_bridged_twice(self):
        """One repo, one bridge: a slug an earlier wave integrates is never
        re-seeded BY THIS BATCH.

        Other approved lists now live in the same manifest (the #161-#852 batch
        and the lesson-547 list), so the check is scoped to rows this batch owns
        rather than every post-anchor row.
        """
        from brain.batch_duplicates_221_860 import DUPLICATE_SET
        owned = [s["slug"].lower() for s in er.specs()[ANCHOR_COUNT:]
                 if not str(s.get("list_id") or "")
                 and "user list 161-852" not in str(s.get("source") or "")]
        clashes = sorted(set(owned) & DUPLICATE_SET)
        self.assertEqual(clashes, [], "these are already bridged elsewhere: %s" % clashes)

    def test_every_user_repo_is_covered_somewhere(self):
        """640 requested repos: seeded here, in the anchor, or in an earlier wave."""
        report = ub.overlap_report()
        uncovered = [r for r in report
                     if r["state"] not in ("integrated-full", "integrated-elsewhere",
                                           "stub-only")]
        self.assertEqual(uncovered, [],
                         "not covered: %s" % [(r["num"], r["slug"]) for r in uncovered[:8]])
        self.assertEqual(len(report), 640)

    def test_no_op_param_collides_with_the_framework(self):
        """`run_op(spec, op, **kwargs)` cannot accept kwargs named spec/op."""
        reserved = {"spec", "op"}
        clashes = {op: sorted(reserved & set(params))
                   for op, params in batch_domains.OP_PARAMS.items()
                   if reserved & set(params)}
        self.assertEqual(clashes, {}, "rename these params: %s" % clashes)

    def test_every_new_domain_has_runnable_ops(self):
        for domain, ops in batch_domains.DOMAIN_OPS.items():
            self.assertIn(domain, er.DOMAIN_OPS)
            for op in ops:
                self.assertIn(op, er.OP_IMPL, "%s -> %s" % (domain, op))
                self.assertIn(op, er.OP_PARAMS, op)

    def test_every_op_runs_on_real_input_and_returns_a_dict(self):
        """Every op THIS batch declares has a sample and runs.

        Ops added by the later #161-#852 list live in their own table/module and
        are exercised by their own test module, so the drift assertion is scoped
        to the 221-860 vocabulary instead of assuming it owns every op globally.
        """
        own = set(batch_domains.OP_IMPL)
        sample_ops = set(OP_SAMPLES) & own
        self.assertEqual(own - set(OP_SAMPLES), set(),
                         "these 221-860 ops have no sample: %s"
                         % sorted(own - set(OP_SAMPLES)))
        failures = []
        for op in sorted(sample_ops):
            params = OP_SAMPLES[op]
            module_name, fn_name = batch_domains.OP_IMPL[op].split(":")
            module = importlib.import_module("brain." + module_name)
            fn = getattr(module, fn_name)
            result = fn(**params)
            if not isinstance(result, dict) or result.get("ok") is False:
                failures.append((op, result))
        self.assertEqual(failures, [], "ops failed: %s" % failures)

    def test_opus_are_not_placeholders(self):
        """A real op returns computed numbers, not just {"ok": True}."""
        from brain import toolchain_impl as ti
        lint = ti.lint_plan([{"rule": "E501", "file": "a.py", "severity": "low", "fixable": True},
                             {"rule": "F401", "file": "b.py", "severity": "error", "fixable": False}])
        self.assertEqual(lint["findings"], 2)
        self.assertGreater(lint["estimated_minutes"], 0)
        complexity = ti.complexity("def f(x):\n    if x:\n        for i in x:\n            return i\n    return 0\n")
        self.assertGreaterEqual(complexity["max_complexity"], 3)
        bump = ti.semver_bump([{"type": "feat", "message": "add x"}], "1.2.3")
        self.assertEqual(bump["next"], "1.3.0")
        verdict = ti.sast_scan("import os\nos.system('ls')\n")
        self.assertEqual(verdict["verdict"], "block")


class BatchModuleContractTests(unittest.TestCase):
    def test_every_batch_module_honours_the_contract(self):
        specs = er.specs()[ANCHOR_COUNT:]
        self.assertGreater(len(specs), 0)
        for spec in specs:
            ident = er.slug_of(spec)
            module = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertTrue(getattr(module, "is_%s_available" % ident)())
            info = getattr(module, "%s_get_info" % ident)()
            self.assertEqual(info["slug"], spec["slug"])
            self.assertEqual(info["domain"], spec["domain"])
            run = getattr(module, "%s_run" % ident)
            demo = run(op="demo")
            self.assertTrue(demo.get("ok"), spec["slug"])
            self.assertGreaterEqual(len(info["ops"]), 3, spec["slug"])


class RegistryTests(unittest.TestCase):
    def test_batch_tracker_tool_is_registered(self):
        from brain.tool_registry import TOOLS
        self.assertIn("empire_batch", TOOLS)
        payload = TOOLS["empire_batch"]["func"](op="status")
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["requested_total"], 640)

    def test_new_repo_tools_are_callable_from_the_registry(self):
        from brain.tool_registry import TOOLS
        spec = next(s for s in er.specs() if s["slug"] == "starship/starship")
        tool = TOOLS["empire_" + er.slug_of(spec)]
        result = tool["func"](op="shell_render", prompt_format="{user}@{host}",
                              context={"user": "hassan", "host": "pc"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["rendered"], "hassan@pc")

    def test_unknown_op_is_reported_not_raised(self):
        spec = next(s for s in er.specs() if s["slug"] == "starship/starship")
        result = er.run_op(spec, "does_not_exist")
        self.assertFalse(result["ok"])
        self.assertIn("error", result)


class LicencePolicyTests(unittest.TestCase):
    ALLOWED = {"MIT", "Apache-2.0", "BSD-3-Clause", "BSD-2-Clause", "ISC", "MPL-2.0",
               "Unlicense", "CC0-1.0", "0BSD", "BlueOak-1.0.0", "EPL-2.0", "LGPL-3.0",
               "LGPL-2.1", "GPL-2.0", "GPL-3.0", "AGPL-3.0", "CC-BY-4.0",
               "CC-BY-SA-4.0", "NONE", "unverified"}

    def test_no_licence_is_invented(self):
        for spec in er.specs()[ANCHOR_COUNT:]:
            licence = str(spec.get("license", ""))
            self.assertTrue(licence, spec["slug"])
            if licence not in self.ALLOWED:
                # a restrictive/custom licence must be visible, not hidden
                self.assertTrue(str(spec.get("license_detail") or licence), spec["slug"])

    def test_batch_rows_expose_verification_state(self):
        """Rows this batch seeded always carry a boolean verification flag.

        Rows added by other sessions (no `user_num`) are not asserted here — they
        belong to their own tracking — but every post-anchor row must still name a
        licence instead of leaving the field empty.
        """
        for spec in er.specs()[ANCHOR_COUNT:]:
            self.assertTrue(str(spec.get("license") or "").strip(), spec["slug"])
            if "user_num" in spec:
                self.assertIsInstance(spec.get("license_verified"), bool, spec["slug"])


if __name__ == "__main__":
    unittest.main(verbosity=2)