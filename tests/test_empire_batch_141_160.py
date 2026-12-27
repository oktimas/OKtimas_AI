"""Tests for Hassan's email/calendar/task repo list (#141-#160, 2026-12-17).

Covers, without mocks:
  * the list itself (20 rows, numbers 141-160, no holes, no duplicates)
  * live-GitHub verdict honesty — every row verified, alias/renames recorded
  * coverage honesty — 9 rows are already owned by earlier lists and are NOT
    re-integrated; only the 11 new rows were seeded
  * curated specs, canon membership, manifest fields and ordering
  * licence honesty — 11/11 read from real upstream licence files (including
    the dual-licensed caldav COPYING.APACHE and proprietary EmailEngine file)
  * the generated module contract for every seeded repo
  * real op behaviour with realistic inputs (all declared ops run ok)
  * memory namespace round-trip and registry/tracker wiring

Run: python -m unittest tests.test_empire_batch_141_160 -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402
from brain import lesson_141_160_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import programme_lesson_141_160 as programme  # noqa: E402
from brain import user_batch_141_160 as ub  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_url_check.json"
STATUS_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_status.json"
LICENCE_FILE = ROOT / "brain" / "data" / "empire_batch_141_160_licenses.json"
LIST_ID = "141_160"


def _manifest() -> list:
    return json.loads(SPECS_FILE.read_text(encoding="utf-8"))


def _by_slug() -> dict:
    return {str(r.get("slug", "")).lower(): r for r in _manifest()}


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), ub.EXPECTED_COUNT)
        self.assertEqual([r["num"] for r in rows], list(range(141, 161)))

    def test_every_row_names_a_repo(self):
        for row in ub.rows():
            self.assertIn("/", row["listed_as"], row["num"])

    def test_github_check_covers_every_row(self):
        data = json.loads(CHECK_FILE.read_text(encoding="utf-8"))
        self.assertEqual(sorted(int(k) for k in data["rows"]), list(range(141, 161)))
        for row in ub.rows():
            self.assertEqual(row["github_status"], "ok", row["listed_as"])

    def test_no_row_is_invented_or_missing(self):
        counts = ub.status()
        self.assertEqual(counts["missing_upstream"], 0)
        self.assertEqual(counts["already_integrated"] + counts["new"], counts["rows"])

    def test_renames_and_owner_typo_alias_are_recorded(self):
        by_num = ub.by_num()
        # Row 141: pasted owner 404 -> explicit alias with evidence, never hidden.
        r141 = by_num[141]
        self.assertEqual(r141["listed_as"], "SpamScanner/mail-parser")
        self.assertEqual(r141["canonical"], "SpamScope/mail-parser")
        self.assertEqual(r141["listed_status"], "not-found")
        self.assertEqual(r141["resolution"], "owner-typo-alias")
        self.assertTrue(r141["note"])
        self.assertEqual(ub.status()["listed_404_resolved"], 1)
        # Upstream renames recorded with owning programme slug preserved.
        self.assertEqual(by_num[145]["canonical"], "PyCalendar/icalendar")
        self.assertEqual(by_num[145]["programme_slug"], "collective/icalendar")
        self.assertEqual(by_num[153]["canonical"], "super-productivity/super-productivity")
        self.assertEqual(by_num[153]["programme_slug"], "johannesjo/super-productivity")
        for row in ub.rows():
            if row["renamed"]:
                self.assertNotEqual(row["listed_as"].lower(), row["canonical"].lower())

    def test_sections_cover_the_whole_list(self):
        sections = ub.sections()
        self.assertEqual(sum(s["rows"] for s in sections), ub.EXPECTED_COUNT)
        self.assertEqual(sections[0]["from"], 141)
        self.assertEqual(sections[-1]["to"], 160)


class CoverageTests(unittest.TestCase):
    def test_curated_specs_are_exactly_the_new_rows(self):
        self.assertEqual(sorted(specs.SPECS), sorted(r["num"] for r in ub.new_rows()))
        self.assertEqual(len(specs.SPECS), 11)

    def test_already_integrated_rows_are_not_reseeded(self):
        """Rows an earlier list owns must still be owned by that earlier list."""
        manifest = _by_slug()
        for row in ub.integrated_rows():
            key = str(row["programme_slug"]).lower()
            self.assertIn(key, manifest, row["canonical"])
            self.assertNotEqual(str(manifest[key].get("list_id")), LIST_ID,
                                "%s was re-seeded by this batch" % row["programme_slug"])
        # Renamed upstream forms of integrated rows are not injected as new rows.
        self.assertNotIn("pycalendar/icalendar", manifest)
        self.assertNotIn("super-productivity/super-productivity", manifest)

    def test_new_rows_are_in_the_manifest(self):
        manifest = _by_slug()
        for row in ub.new_rows():
            key = row["canonical"].lower()
            self.assertIn(key, manifest)
            self.assertEqual(str(manifest[key].get("list_id")), LIST_ID)
            self.assertEqual(int(manifest[key]["user_num"]), row["num"])
        r141 = manifest["spamscope/mail-parser"]
        self.assertEqual(r141["resolution"], "owner-typo-alias")
        self.assertEqual(r141["listed_as"], "SpamScanner/mail-parser")

    def test_new_rows_are_in_canon(self):
        want = canon.canonical_set()
        for row in ub.new_rows():
            self.assertIn(row["canonical"].lower(), want)
        for slug in programme.LESSON_SLUGS:
            self.assertIn(slug.lower(), want)

    def test_manifest_rows_have_the_expected_fields(self):
        manifest = _by_slug()
        fields = ("num", "slug", "name", "license", "domain", "summary",
                  "extra_ops", "link_status", "license_verified", "license_source",
                  "license_detail", "license_evidence", "user_num", "list_id",
                  "source", "flag", "resolution")
        for row in ub.new_rows():
            entry = manifest[row["canonical"].lower()]
            for field in fields:
                self.assertIn(field, entry, (row["canonical"], field))
            self.assertEqual(entry["link_status"], "ok")

    def test_manifest_order_matches_canonical_order(self):
        exposed = [s["slug"].lower() for s in _manifest()]
        canonical = [s.lower() for s in canon.canonical_slugs()]
        filtered = [s for s in canonical if s in set(exposed)]
        self.assertEqual(exposed, filtered, "manifest order diverges from canonical order")
        self.assertLessEqual(len(exposed), len(canonical))

    def test_status_counts_are_consistent(self):
        counts = ub.status()
        self.assertEqual(counts["rows"], 20)
        self.assertEqual(counts["github_ok"], 20)
        self.assertEqual(counts["already_integrated"], 9)
        self.assertEqual(counts["new"], 11)
        self.assertEqual(counts["new_in_manifest"], 11)
        self.assertEqual(counts["new_missing_from_manifest"], 0)
        self.assertEqual(counts["new_license_file_proven"], 11)
        self.assertEqual(counts["alias_resolved"], 1)
        self.assertEqual(ub.missing(), [])


class LicenceTests(unittest.TestCase):
    def test_every_new_row_has_file_licence_evidence(self):
        ledger = json.loads(LICENCE_FILE.read_text(encoding="utf-8"))
        self.assertEqual(int(ledger.get("file_proven")), 11)
        for row in ub.new_rows():
            self.assertTrue(row.get("license"), row["canonical"])
            self.assertEqual(row.get("license_source"), "file", row["canonical"])
            self.assertTrue(row.get("license_verified"), row["canonical"])
            self.assertTrue(row.get("license_evidence"), row["canonical"])
            self.assertIn(row["num"], ub._licence_map())

    def test_verified_only_on_file_proof(self):
        for row in ub.new_rows():
            if row.get("license_verified"):
                self.assertEqual(row.get("license_source"), "file", row["canonical"])

    def test_licences_match_the_real_upstream_files(self):
        expected = {
            "SpamScope/mail-parser": ("Apache-2.0", "LICENSE.txt"),
            "mailgun/talon": ("Apache-2.0", "LICENSE"),
            "postalsys/emailengine": ("LicenseRef-EmailEngine-3.1", "LICENSE_EMAILENGINE.txt"),
            "nylas/nylas-python": ("MIT", "LICENSE"),
            "python-caldav/caldav": ("Apache-2.0", "COPYING.APACHE"),
            "kewisch/ical.js": ("MPL-2.0", "LICENSE"),
            "jkbrzt/rrule": ("BSD-3-Clause", "LICENCE"),
            "pimutils/khal": ("MIT", "COPYING"),
            "pimutils/vdirsyncer": ("BSD-2-Clause", "LICENSE"),
            "GothenburgBitFactory/taskwarrior": ("MIT", "LICENSE"),
            "nodemailer/mailparser": ("MIT", "LICENSE"),
        }
        by_slug = {r["canonical"]: r for r in ub.new_rows()}
        for slug, (lic, filename) in expected.items():
            self.assertIn(slug, by_slug)
            row = by_slug[slug]
            self.assertEqual(row["license"], lic, slug)
            self.assertIn("/HEAD/" + filename, row["license_evidence"], slug)

    def test_special_licence_notes_are_explicit(self):
        by_slug = {r["canonical"]: r for r in ub.new_rows()}
        caldav = by_slug["python-caldav/caldav"]
        self.assertIn("dual-licensed", caldav["license_detail"])
        self.assertIn("Apache-2.0", caldav["license_detail"])
        engine = by_slug["postalsys/emailengine"]
        self.assertIn("proprietary", engine["license_detail"].lower())
        self.assertIn("no upstream code copied", engine["license_detail"].lower())


class ModuleContractTests(unittest.TestCase):
    def test_every_new_row_has_a_module_with_the_contract(self):
        manifest = _by_slug()
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            ident = er.slug_of(spec)
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertTrue(getattr(mod, "is_%s_available" % ident)())
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertTrue(info["available"])
            self.assertEqual(info["slug"], row["canonical"])
            self.assertEqual(info["list_id"], LIST_ID)
            self.assertTrue(info["url"].startswith("https://github.com/"))
            self.assertIn("demo", info["ops"])
            out = getattr(mod, "%s_run" % ident)(op="demo")
            self.assertTrue(out.get("ok"), (row["canonical"], out))
            self.assertIn("example", out)
            missing = getattr(mod, "%s_run" % ident)(op="__missing_op__")
            self.assertFalse(missing["ok"])
            self.assertIn("error", missing)

    def test_every_declared_op_resolves_to_a_shared_engine(self):
        manifest = _by_slug()
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            for op in er.ops_of(spec):
                if op == "demo":
                    continue
                self.assertIsNotNone(er.impl_for(op), (row["canonical"], op))

    def test_every_declared_op_runs_ok_with_realistic_inputs(self):
        samples = {
            "mail_plan": dict(goal="sync inbound mail", target="imap",
                              platform="emailengine"),
            "mail_auth_check": dict(text="SPF DKIM DMARC alignment for sender",
                                    format="text"),
            "mail_budget": dict(count=500, size=120, budget=1000),
            "time_plan": dict(goal="schedule weekly calendar sync",
                              target="caldav", platform="khal"),
            "tz_check": dict(text="Europe/Berlin UTC offset check", format="text"),
            "duration_budget": dict(count=10, size=30, budget=120),
            "cron_check": dict(expr="*/15 * * * *", count=3),
            "schedule_plan": dict(jobs=[{"name": "sync", "cadence": "15m"},
                                        {"name": "digest", "cadence": "1h"}],
                                  timezone="UTC"),
            "queue_plan": dict(queues=[{"name": "jobs", "rate": 10},
                                       {"name": "mail", "rate": 5}], workers=4),
            "retry_policy": dict(operation={"name": "fetch", "attempts": 3,
                                            "base_delay": 1}),
            "task_queue_plan": dict(goal="sync tasks from taskwarrior",
                                    target="taskwarrior", platform="cli"),
            "queue_check": dict(text="queue depth 10 retry ok", format="text"),
            "backlog_budget": dict(count=20, size=15, budget=300),
        }
        manifest = _by_slug()
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            for op in er.ops_of(spec):
                if op == "demo":
                    continue
                out = er.run_op(spec, op, **samples[op])
                self.assertTrue(out.get("ok"), (row["canonical"], op, out))
                self.assertIn("slug", out)

    def test_domain_ops_are_the_expected_shared_vocabulary(self):
        manifest = _by_slug()
        expected = {
            "email-server": ["demo", "mail_plan", "mail_auth_check", "mail_budget"],
            "datetime": ["demo", "time_plan", "tz_check", "duration_budget"],
            "scheduling": ["demo", "cron_check", "schedule_plan", "queue_plan",
                           "retry_policy"],
            "task-queue": ["demo", "task_queue_plan", "queue_check", "backlog_budget"],
        }
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            self.assertEqual(er.ops_of(spec), expected[spec["domain"]],
                             row["canonical"])


class MemoryTests(unittest.TestCase):
    def test_memory_add_and_search_round_trip(self):
        row = ub.new_rows()[0]
        manifest = _by_slug()
        spec = manifest[row["canonical"].lower()]
        ident = er.slug_of(spec)
        mod = importlib.import_module("brain.empire_%s_integration" % ident)
        add = getattr(mod, "%s_memory_add" % ident)
        search = getattr(mod, "%s_memory_search" % ident)
        token = "oktimas-batch141-memory-probe"
        add("%s: probe artefact" % token)
        hits = search(token, k=3)
        self.assertIsInstance(hits, list)
        self.assertIn(token, str(hits))

    def test_memory_namespaces_are_isolated(self):
        rows = ub.new_rows()
        a, b = rows[0], rows[1]
        manifest = _by_slug()
        ma = importlib.import_module(
            "brain.empire_%s_integration" % er.slug_of(manifest[a["canonical"].lower()]))
        mb = importlib.import_module(
            "brain.empire_%s_integration" % er.slug_of(manifest[b["canonical"].lower()]))
        token = "oktimas-batch141-isolation-probe"
        getattr(ma, "%s_memory_add" % er.slug_of(manifest[a["canonical"].lower()]))(
            "%s only in namespace A" % token)
        hits_b = getattr(mb, "%s_memory_search" % er.slug_of(manifest[b["canonical"].lower()]))(
            token, k=3)
        self.assertNotIn(token, str(hits_b))


class RegistryTests(unittest.TestCase):
    def test_tracker_tool_is_registered(self):
        from brain import tool_registry as tr
        self.assertIn("user_batch_141_160", tr.TOOLS)
        func = tr.TOOLS["user_batch_141_160"]["func"]
        out = func(action="status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], ub.EXPECTED_COUNT)
        self.assertEqual(out["new"], len(specs.SPECS))
        aliases = func(action="aliases")
        self.assertTrue(aliases["ok"])
        self.assertEqual(aliases["count"], 3)
        lic = func(action="licence", num=146)
        self.assertTrue(lic["ok"])
        self.assertEqual(lic["license"], "Apache-2.0")

    def test_every_new_repo_tool_is_callable(self):
        tools = er.tools()
        manifest = _by_slug()
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            key = "empire_" + er.slug_of(spec)
            self.assertIn(key, tools, row["canonical"])
            out = tools[key]["func"](op="demo")
            self.assertTrue(out.get("ok"), (row["canonical"], out))


if __name__ == "__main__":
    unittest.main(verbosity=2)
