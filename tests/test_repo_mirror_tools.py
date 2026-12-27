"""Tests for brain.repo_mirror_tools — the agent-facing view of the local mirror.

The mirror itself (D:\\OKTIMAS_REPOS, ~1050 repos) is machine-specific and may be
absent, so these tests focus on the contract:
  * the six tools are registered and callable
  * every tool returns a string and never raises, whatever it is handed
  * paths that escape a checkout are refused
  * a missing mirror produces a clear message, not a crash

Anything that needs the real index is skipped when the mirror is not present.
"""
from __future__ import annotations

import importlib
import os
import unittest

from brain import repo_mirror_tools as rmt
from brain import tool_registry as tr

TOOL_NAMES = [
    "repo_mirror_stats",
    "repo_mirror_search",
    "repo_mirror_show",
    "repo_mirror_read",
    "repo_mirror_tree",
    "repo_mirror_list",
    "repo_mirror_grep",
    "repo_mirror_brief",
    "repo_mirror_verify",
]

MIRROR_PRESENT = os.path.isfile(os.path.join(rmt.MIRROR, rmt.INDEX))
SEARCH_PRESENT = os.path.isfile(os.path.join(rmt.MIRROR, rmt.SEARCH_INDEX))


def _reload_with_mirror(path: str):
    """Point the module at another mirror directory and reload it."""
    old = os.environ.get("OKTIMAS_REPO_MIRROR")
    os.environ["OKTIMAS_REPO_MIRROR"] = path
    try:
        mod = importlib.reload(rmt)
        mod._cache.clear()
        return mod
    finally:
        if old is None:
            os.environ.pop("OKTIMAS_REPO_MIRROR", None)
        else:
            os.environ["OKTIMAS_REPO_MIRROR"] = old


class TestRegistration(unittest.TestCase):
    def test_all_tools_registered(self):
        for name in TOOL_NAMES:
            self.assertIn(name, tr.TOOLS, f"{name} not in tool registry")
            spec = tr.TOOLS[name]
            self.assertIn("func", spec)
            self.assertIn("desc", spec)
            self.assertTrue(callable(spec["func"]))
            self.assertIsInstance(spec.get("params"), list)
            self.assertFalse(spec.get("requires_auth", False),
                             f"{name} should not require auth (local files)")

    def test_tool_specs_shape(self):
        # the module grew archive_* helpers; every declared mirror tool must still
        # be present and nothing unrelated may leak into the set
        specs = rmt.repo_mirror_tools()
        self.assertTrue(set(TOOL_NAMES) <= set(specs))
        self.assertTrue(all(k.startswith(("repo_mirror_", "repo_archive_"))
                            for k in specs), sorted(specs))


class TestNeverRaises(unittest.TestCase):
    """Every tool must return a string and never raise, for hostile input."""

    def _call(self, name: str, **kwargs) -> str:
        out = tr.TOOLS[name]["func"](**kwargs)
        self.assertIsInstance(out, str)
        return out

    def test_empty_arguments(self):
        self.assertTrue(self._call("repo_mirror_stats"))
        self.assertIn("❌", self._call("repo_mirror_search", query=""))
        self.assertIn("❌", self._call("repo_mirror_show", slug=""))
        self.assertIn("❌", self._call("repo_mirror_read", slug="", path=""))
        self.assertIn("❌", self._call("repo_mirror_tree", slug=""))

    def test_bogus_arguments(self):
        self.assertIn("❌", self._call("repo_mirror_show", slug="does/not-exist"))
        self.assertIn("❌", self._call("repo_mirror_read", slug="does/not-exist", path="README.md"))
        self.assertIn("❌", self._call("repo_mirror_tree", slug="does/not-exist"))
        self.assertIn("❌", self._call("repo_mirror_list", domain="no-such-domain-xyz"))

    def test_bad_types_tolerated(self):
        # limit/depth arrive as strings from some callers; must not explode
        self.assertTrue(self._call("repo_mirror_search", query="rag", limit="not-a-number"))
        self.assertTrue(self._call("repo_mirror_list", domain="", limit="junk"))


class TestPathSafety(unittest.TestCase):
    """A read may never escape the checkout that owns it."""

    def test_traversal_rejected(self):
        if not MIRROR_PRESENT:
            self.skipTest("mirror not present")
        idx = rmt._load(rmt.INDEX) or {}
        repos = idx.get("repos") or {}
        if not repos:
            self.skipTest("mirror index empty")
        slug = next(iter(repos))

        for evil in ("../../../../Windows/win.ini", "..\\..\\..\\..\\Windows\\win.ini",
                     "C:/Windows/win.ini", "/etc/passwd"):
            out = rmt.repo_mirror_read(slug=slug, path=evil)
            self.assertIn("❌", out, f"path {evil!r} was not refused")


class TestMissingMirror(unittest.TestCase):
    """With no mirror present the tools must explain, not crash."""

    def test_graceful_when_absent(self):
        mod = _reload_with_mirror(os.path.join(os.path.dirname(__file__), "_no_such_mirror_"))
        try:
            self.assertIn("❌", mod.repo_mirror_stats())
            self.assertIn("❌", mod.repo_mirror_search(query="anything"))
            self.assertIn("❌", mod.repo_mirror_show(slug="a/b"))
            self.assertIn("❌", mod.repo_mirror_list())
        finally:
            importlib.reload(rmt)
            rmt._cache.clear()


class TestGrep(unittest.TestCase):
    """Content search must be scoped, fast, and honest about refusals."""

    def test_requires_scope(self):
        out = rmt.repo_mirror_grep(pattern="anything")
        self.assertIn("❌", out)
        self.assertIn("slug", out)

    def test_bad_regex_is_reported(self):
        out = rmt.repo_mirror_grep(pattern="[unclosed", slug="x/y")
        self.assertIn("❌", out)
        self.assertIn("regex", out)

    def test_empty_pattern(self):
        self.assertIn("❌", rmt.repo_mirror_grep(pattern=""))

    def test_unknown_slug(self):
        self.assertIn("❌", rmt.repo_mirror_grep(pattern="x", slug="no/such-repo"))

    def test_unknown_domain(self):
        self.assertIn("❌", rmt.repo_mirror_grep(pattern="x", domain="no-such-domain"))

    def test_finds_real_symbol_when_mirror_present(self):
        if not MIRROR_PRESENT:
            self.skipTest("mirror not present")
        repos = (rmt._load(rmt.INDEX) or {}).get("repos") or {}
        slug = "gusye1234/nano-graphrag"
        if slug not in repos:
            self.skipTest(f"{slug} not mirrored here")
        out = rmt.repo_mirror_grep(pattern="class GraphRAG", slug=slug, limit=5)
        self.assertIn("graphrag.py", out.replace("\\", "/"))
        self.assertIn("class GraphRAG", out)


class TestBrief(unittest.TestCase):
    def test_empty_topic(self):
        self.assertIn("❌", rmt.repo_mirror_brief(topic=""))

    def test_brief_contains_evidence(self):
        if not (MIRROR_PRESENT and SEARCH_PRESENT):
            self.skipTest("mirror/search index not present")
        out = rmt.repo_mirror_brief(topic="graph rag", repos=2, max_bytes=120)
        self.assertIn("DOSSIER", out)
        # must carry real pointers, not just prose
        self.assertIn("path", out)
        self.assertIn("nano-graphrag", out.lower())


class TestVerify(unittest.TestCase):
    def test_empty_slug(self):
        self.assertIn("❌", rmt.repo_mirror_verify(slug=""))

    def test_unknown_slug(self):
        self.assertIn("❌", rmt.repo_mirror_verify(slug="no/such-repo"))

    def test_reports_head_and_file_count(self):
        if not MIRROR_PRESENT:
            self.skipTest("mirror not present")
        repos = (rmt._load(rmt.INDEX) or {}).get("repos") or {}
        slug = "gusye1234/nano-graphrag"
        if slug not in repos:
            self.skipTest(f"{slug} not mirrored here")
        out = rmt.repo_mirror_verify(slug=slug)
        self.assertIn(slug, out)
        self.assertIn("HEAD", out)
        self.assertIn("files", out)
        self.assertNotIn("❌", out)


class TestRealMirror(unittest.TestCase):
    """End-to-end against the actual mirror, when this machine has one."""

    def setUp(self):
        if not MIRROR_PRESENT:
            self.skipTest("repo mirror not present on this machine")

    def test_stats_mentions_repo_count(self):
        out = rmt.repo_mirror_stats()
        self.assertIn("cloned", out)
        self.assertNotIn("❌", out)

    def test_search_finds_graphrag(self):
        if not SEARCH_PRESENT:
            self.skipTest("search index not built")
        out = rmt.repo_mirror_search(query="graph rag", limit=5)
        self.assertIn("nano-graphrag", out.lower())

    def test_show_then_read(self):
        idx = rmt._load(rmt.INDEX) or {}
        slug = "gusye1234/nano-graphrag"
        repos = idx.get("repos") or {}
        if slug not in repos:
            self.skipTest(f"{slug} not in this mirror")
        show = rmt.repo_mirror_show(slug=slug)
        self.assertIn(slug, show)
        self.assertIn(repos[slug]["path"], show)

        readme = next((e for e in repos[slug].get("entry") or []
                       if e.lower().startswith("readme")), None)
        if readme:
            body = rmt.repo_mirror_read(slug=slug, path=readme, max_bytes=500)
            self.assertIn(slug, body)
            self.assertNotIn("❌", body.split("\n")[0])


if __name__ == "__main__":
    unittest.main()
