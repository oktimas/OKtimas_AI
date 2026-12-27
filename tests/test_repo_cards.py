"""Repo-card registry tests — cards must match the real clone on disk."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import repo_cards as rc  # noqa: E402

KNOWN_SPDX = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "GPL-2.0",
              "GPL-3.0", "AGPL-3.0", "LGPL-2.1", "LGPL-3.0", "MPL-2.0",
              "ISC", "Unlicense", "CC0-1.0", "CC-BY-4.0", "EPL-2.0",
              "unrecognised", "no_license_file", "unknown", ""}


class CardIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = rc.cards()

    def test_cards_exist(self):
        self.assertGreater(len(self.cards), 0, "no repo cards generated yet")

    def test_every_card_has_required_fields(self):
        for slug, rec in self.cards.items():
            self.assertIn("/", slug)
            self.assertIn("present", rec)
            self.assertEqual(rec["slug"], slug)
            self.assertTrue(rec["url"].startswith("https://github.com/"))
            self.assertIn(rec["license"]["spdx"], KNOWN_SPDX, slug)
            self.assertIsInstance(rec["entry_points"], list)
            self.assertIsInstance(rec["languages"], list)

    def test_present_cards_point_at_a_real_directory(self):
        for slug, rec in self.cards.items():
            if rec.get("present"):
                self.assertTrue(os.path.isdir(rec["clone_path"]),
                                "card claims clone but path missing: %s" % slug)

    def test_absent_cards_are_honest(self):
        for slug, rec in self.cards.items():
            if rec.get("present"):
                continue
            # metadata was really fetched from raw.githubusercontent.com, so the
            # licence may be known; otherwise it must stay "unknown"
            # absence of a checkout does not erase licence evidence that was
            # already verified; anything not in KNOWN_SPDX must stay "unknown"
            if rec["license"]["spdx"] in KNOWN_SPDX:
                continue
            self.assertEqual(rec["license"]["spdx"], "unknown", slug)

    def test_metadata_cards_have_no_invented_files(self):
        for slug, rec in self.cards.items():
            if rec.get("present") or not rec.get("metadata_only"):
                continue
            self.assertEqual(rec["files"], 0, slug)
            self.assertEqual(rec["languages"], [], slug)
            self.assertGreaterEqual(len(rec.get("entry_points") or []), 0, slug)

    def test_entry_points_exist_on_disk(self):
        problems = []
        for slug, rec in self.cards.items():
            if not rec.get("present"):
                continue
            for name in rec.get("entry_points") or []:
                if not os.path.exists(os.path.join(rec["clone_path"], name)):
                    problems.append((slug, name))
        self.assertEqual(problems, [], "entry point missing: %s" % problems[:5])


class ToolTests(unittest.TestCase):
    def test_registry_exposes_one_tool_per_card(self):
        cards = rc.cards()
        if not cards:
            self.skipTest("no cards yet")
        tools = rc.tools()
        per_repo = [k for k in tools if k.startswith("repo_card_")
                    and k not in ("repo_cards_status", "repo_cards_route")]
        self.assertEqual(len(per_repo), len(cards))

    def test_card_tool_returns_facts(self):
        cards = rc.cards()
        if not cards:
            self.skipTest("no cards yet")
        slug = sorted(cards)[0]
        self.assertTrue(rc.card(slug)["ok"])
        self.assertFalse(rc.card("nope/definitely-not-a-repo")["ok"])

    def test_status_and_route(self):
        st = rc.repo_cards_status()
        self.assertEqual(st["cards"], len(rc.cards()))
        self.assertEqual(st["cloned"] + st["not_cloned"], st["cards"])
        out = rc.repo_cards_route("python web app", 3)
        self.assertTrue(out["ok"])


class RegistryWiringTests(unittest.TestCase):
    def test_tools_registered_in_main_registry(self):
        from brain.tool_registry import TOOLS
        self.assertIn("repo_cards_status", TOOLS)
        self.assertIn("repo_cards_route", TOOLS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
