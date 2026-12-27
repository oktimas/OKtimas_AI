# -*- coding: utf-8 -*-
"""CAD/CNC 690-list — native integration tests (Hassan ka hukam 2026-12-10).

Kya saabit karte hain:
  1. List integrity: 690 rows, unique slugs, 1..690 sequence, sab GitHub URLs.
  2. Wave table list ke sath 100% match (koi row chhooti nahi, koi extra nahi).
  3. Har repo ka tool: callable, desc, params — total 693 tools (690 + master trio).
  4. Bridge asli clone data deta hai (path/license/files) — jhoot nahi bolta.
  5. Read-only safety: clone ke bahar path block, network import nahi.
  6. Registry me tools asal me registered hain (TOOLS dict).
  7. `repo690` master tool: list/search/coverage/spec/info.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import repo_clone_bridge as bridge            # noqa: E402
from brain import wave_repos_cad690 as wave            # noqa: E402
from scripts import cad690_engine as eng                # noqa: E402


class Cad690ListTests(unittest.TestCase):
    def test_rows_are_690_and_complete(self):
        rows = eng.parse_list()
        self.assertEqual(len(rows), 690)
        self.assertEqual([r["n"] for r in rows], list(range(1, 691)))

    def test_slugs_unique(self):
        rows = eng.parse_list()
        slugs = [r["slug"] for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_all_urls_are_github(self):
        for row in eng.parse_list():
            self.assertIn("github.com/", row["url"], row["slug"])
            self.assertIn("/", row["url"].split("github.com/")[1], row["slug"])

    def test_verify_requested_flags_kept(self):
        flagged = [r["n"] for r in eng.parse_list() if r["verify_requested"]]
        # Hassan ne 10 rows par "(check karo)" likha tha — wo flag survive karta hai
        self.assertEqual(flagged, [12, 45, 85, 87, 106, 107, 113, 114, 359, 447])


class Cad690TableTests(unittest.TestCase):
    def test_table_matches_list(self):
        rows = eng.parse_list()
        self.assertEqual(len(wave.REPOS), len(rows))
        for row, rep in zip(rows, wave.REPOS):
            self.assertEqual(row["n"], rep["n"])
            self.assertEqual(row["slug"], rep["slug"])
            self.assertEqual(row["url"], rep["url"])

    def test_every_row_has_license_field(self):
        for rep in wave.REPOS:
            self.assertTrue(rep["license"], rep["slug"])

    def test_counts_consistent(self):
        spec = wave.spec()
        self.assertEqual(spec["total"], 690)
        self.assertEqual(sum(spec["counts"].values()), 690)
        for key in spec["counts"]:
            self.assertIn(key, ("CLONED", "SOURCE_NO_GIT", "REFS_ONLY", "MISSING"))


class Cad690ToolsTests(unittest.TestCase):
    def test_tool_count_and_names(self):
        tools = wave.wave_repo_tools()
        self.assertEqual(len(tools), 690 + 3)
        for rep in wave.REPOS:
            key = "repo690_%d_%s" % (rep["n"], rep["short"])
            self.assertIn(key, tools)
            spec = tools[key]
            self.assertTrue(spec["desc"])
            self.assertTrue(spec["params"])
            self.assertTrue(callable(spec["func"]))
        for extra in ("repo690", "repo690_coverage", "repo690_spec"):
            self.assertIn(extra, tools)

    def test_per_repo_tool_accepts_op_kwargs(self):
        tools = wave.wave_repo_tools()
        key = "repo690_1_cadquery"
        self.assertIn(key, tools)
        result = tools[key]["func"](op="status")
        self.assertIn("ok", result)



def _find_live_slug():
    for r in wave.REPOS:
        if not bridge.locate(r["slug"]):
            continue
        if (bridge.op_status(r["slug"]).get("files") or 0) >= 20:
            return r["slug"]
    return ""


LIVE_SLUG = _find_live_slug()


class Cad690BridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.present = [r for r in wave.REPOS if bridge.locate(r["slug"])]
        cls.absent = [r for r in wave.REPOS if not bridge.locate(r["slug"])]
        # Working-tree wale repo ko DYNAMICALLY chuno: environment me clones
        # hydrate/dehydrate hote rehte hain (2026-12-16: cadquery tree khaali
        # ho gaya tha), is liye kisi ek slug par test depend nahi karta.
        cls.live = None
        for r in cls.present:
            st = bridge.op_status(r["slug"])
            if (st.get("files") or 0) >= 20:
                cls.live = r["slug"]
                break

    def test_bridge_has_nowhere_to_write(self):
        with open(bridge.__file__, encoding="utf-8") as fh:
            src = fh.read()
        for bad in ("urllib", "requests", "socket", "http.client", "subprocess"):
            self.assertNotIn(bad + ".", src, "%s must stay absent (read-only)" % bad)
        for bad in ("os.remove", "shutil.rmtree", "os.rename"):
            self.assertNotIn(bad, src)

    def test_missing_repo_is_honest(self):
        if not self.absent:
            self.skipTest("sab repos cloned — missing case maujood nahi")
        rep = self.absent[0]
        out = bridge.dispatch(rep["slug"], op="info")
        self.assertTrue(out["ok"])
        self.assertFalse(out["present"])
        scan = bridge.dispatch(rep["slug"], op="scan")
        self.assertFalse(scan["ok"])
        self.assertFalse(scan["present"])

    @unittest.skipUnless(LIVE_SLUG, "koi hydrated clone nahi mila")
    def test_info_on_cloned_repo(self):
        out = bridge.op_info(LIVE_SLUG)
        self.assertTrue(out["ok"])
        self.assertTrue(out["present"])
        self.assertTrue(out["license"], "license field khaali nahi hona chahiye")
        self.assertIn("license", out)
        self.assertTrue(os.path.isdir(out["clone_path"]))

    @unittest.skipUnless(LIVE_SLUG, "koi hydrated clone nahi mila")
    def test_read_real_file(self):
        # koi bhi asli text file jo repo me ho (README/entry point) — content
        # upstream ke sath badalta rehta hai, is liye pehle discover karte hain
        listing = bridge.dispatch(LIVE_SLUG, op="list")
        self.assertTrue(listing["ok"])
        candidates = [e["name"] for e in listing["entries"]
                      if not e["dir"] and e["name"].lower().startswith(
                          ("readme", "setup.py", "pyproject", "license"))]
        if not candidates:
            self.skipTest("koi text file nahi mili (clone adhoora?) ")
        out = bridge.dispatch(LIVE_SLUG, op="read", path=candidates[0])
        self.assertTrue(out["ok"], out)
        self.assertIn("text", out)
        self.assertGreater(out["bytes"], 10)

    @unittest.skipUnless(LIVE_SLUG, "koi hydrated clone nahi mila")
    def test_path_traversal_blocked(self):
        out = bridge.dispatch(LIVE_SLUG, op="read", path="../../setup.py")
        self.assertFalse(out["ok"])
        self.assertTrue(out.get("blocked"), out)

    @unittest.skipUnless(LIVE_SLUG, "koi hydrated clone nahi mila")
    def test_grep_and_list(self):
        listing = bridge.dispatch(LIVE_SLUG, op="list")
        self.assertTrue(listing["ok"])
        self.assertGreater(listing["count"], 3)
        grep = bridge.dispatch(LIVE_SLUG, op="grep", pattern="def |import ",
                               ext="py", limit=5)
        self.assertTrue(grep["ok"])
        self.assertGreaterEqual(grep["hit_count"], 1, grep)

    def test_bundle_op_is_honest(self):
        out = bridge.dispatch(LIVE_SLUG, op="bundle")
        self.assertTrue(out["ok"])
        # local clone hai to cloud bundle na hone par bhi honest jawab
        self.assertIn("present", out)
        if out["present"]:
            self.assertTrue(out.get("bundle_path"))
            self.assertIn("restore_hint", out)

    def test_ops_list_includes_bundle(self):
        self.assertIn("bundle", wave.OPS)
        self.assertIn("bundle", bridge._OPS)

    def test_unknown_op_is_reported(self):
        out = bridge.dispatch(LIVE_SLUG, op="delete_everything")
        self.assertFalse(out["ok"])
        self.assertIn("ops", out)


class Cad690MasterToolTests(unittest.TestCase):
    def test_list_and_search(self):
        listed = wave.tool_repo690(op="list", limit=5)
        self.assertTrue(listed["ok"])
        self.assertEqual(listed["total"], 690)
        found = wave.tool_repo690(op="search", query="cadquery")
        self.assertGreaterEqual(found["count"], 1)

    def test_spec_and_coverage(self):
        spec = wave.tool_repo690_spec(limit=3)
        self.assertTrue(spec["ok"])
        self.assertEqual(spec["total"], 690)
        self.assertEqual(len(spec["rows"]), 3)
        cov = wave.tool_repo690_coverage()
        self.assertTrue(cov["ok"])
        self.assertEqual(cov["total"], 690)
        self.assertEqual(cov["present"] + cov["missing"], 690)

    def test_info_by_number_and_slug(self):
        by_number = wave.tool_repo690(op="info", slug="1")
        self.assertTrue(by_number["ok"])
        self.assertEqual(by_number["n"], 1)
        by_slug = wave.tool_repo690(op="info", slug="1c")
        self.assertFalse(by_slug["ok"])


class Cad690RegistryTests(unittest.TestCase):
    def test_tools_registered_in_master_registry(self):
        from brain.tool_registry import TOOLS
        missing = []
        for rep in wave.REPOS:
            key = "repo690_%d_%s" % (rep["n"], rep["short"])
            if key not in TOOLS:
                missing.append(key)
        self.assertEqual(missing, [], "registry me missing: %d" % len(missing))
        self.assertIn("repo690", TOOLS)
        self.assertIn("repo690_coverage", TOOLS)
        self.assertIn("repo690_spec", TOOLS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
