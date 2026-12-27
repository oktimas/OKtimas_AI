"""repo911 contract test — one test file covering all 911 repo integrations.

Why aggregate instead of 911 test files
---------------------------------------
Per-repo test files would add 911 files and 911 discovery imports for what is
one shared implementation (brain/repo911_core.py). This test proves the whole
fleet at once: every declaration imports, exposes the contract, honours the
approval gate, and the registry gateway is registered.

Legacy (thin) adapters from the 2026-12-07 wave are covered by the same
contract — their public surface (info / tool_catalog) is a superset subset.
"""
from __future__ import annotations

import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAIN = ROOT / "brain"
MANIFEST = ROOT / "docs" / "repo911" / "MANIFEST.json"


def discover_modules() -> dict[int, str]:
    """number -> module name for every brain/repo911_<n>_*.py"""
    found: dict[int, str] = {}
    rx = re.compile(r"^(repo911_(\d+)_.+)\.py$")
    for entry in sorted(BRAIN.iterdir()):
        m = rx.match(entry.name)
        if m:
            found[int(m.group(2))] = m.group(1)
    return found


class Repo911ManifestTests(unittest.TestCase):
    def test_manifest_is_complete_and_numbered(self):
        rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 911)
        self.assertEqual([r["number"] for r in rows], list(range(1, 912)))

    def test_urls_unique_and_well_formed(self):
        rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
        urls = [r["url"] for r in rows]
        self.assertEqual(len(urls), len(set(urls)), "duplicate upstream url in manifest")
        for r in rows:
            self.assertRegex(r["url"], r"^https://github\.com/[^/]+/[^/]+$")
            self.assertRegex(r["slug"], r"^[a-z0-9._-]+__[a-z0-9._-]+$")


class Repo911FleetTests(unittest.TestCase):
    """Every repo911 adapter must satisfy the same contract.

    One pass over all 911 modules (import once, assert twice) because
    importing 911 modules is the expensive part on a OneDrive workspace.
    Set REPO911_SKIP_FLEET=1 to skip the full sweep in tight local loops.
    """

    @classmethod
    def setUpClass(cls):
        cls.modules = discover_modules()
        cls.imported: dict[int, object] = {}

    def test_all_911_declared(self):
        self.assertEqual(len(self.modules), 911,
                         f"missing numbers: {sorted(set(range(1, 912)) - set(self.modules))[:15]}")

    def test_fleet_contract(self):
        if os.environ.get("REPO911_SKIP_FLEET") == "1":
            self.skipTest("REPO911_SKIP_FLEET=1")
        import importlib
        for number, name in self.modules.items():
            mod = importlib.import_module(f"brain.{name}")
            self.imported[number] = mod
            with self.subTest(number=number, module=name):
                self.assertTrue(callable(getattr(mod, "info", None)))
                info = mod.info()
                self.assertEqual(info["number"], number)
                self.assertIsInstance(info["license"], str)
                # invariant that matters for trust: no adapter may call an LLM
                self.assertTrue(info["no_implicit_llm_call"])
                self.assertIsInstance(info["approval_required"], bool)

                catalog = getattr(mod, "tool_catalog", None)
                if catalog is None:
                    continue
                gated = catalog(approved=False)
                if info["approval_required"]:
                    # gated adapter must refuse without approval
                    self.assertFalse(gated["ok"], "read must fail without approved=true")
                    self.assertIn("approved", gated["error"])
                else:
                    # declared Tier-0 local read: allowed, but must stay local
                    self.assertNotIn("network", str(gated).lower())


class Repo911GatewayTests(unittest.TestCase):
    def test_gateway_registered_in_tool_registry(self):
        from brain import tool_registry
        self.assertIn("repo911", tool_registry.TOOLS)
        spec = tool_registry.TOOLS["repo911"]
        self.assertEqual(set(spec["params"]),
                         {"action", "repo", "query", "category", "limit", "approved"})
        self.assertIn("911", spec["desc"])

    def test_gateway_lists_and_reports_stats(self):
        from brain import tool_registry
        listed = tool_registry.TOOLS["repo911"]["func"](action="list", limit=5)
        self.assertTrue(listed["ok"])
        self.assertEqual(listed["total"], 911)
        stats = tool_registry.TOOLS["repo911"]["func"](action="stats")
        self.assertTrue(stats["ok"])
        self.assertEqual(stats["total"], 911)

    def test_gateway_selectors_by_number_slug_and_name(self):
        from brain import repo911_gateway as gw
        by_number = gw.tool_repo911(action="info", repo=1)
        self.assertTrue(by_number["ok"])
        self.assertEqual(by_number["result"]["number"], 1)
        by_slug = gw.tool_repo911(action="info", repo="wong2__awesome-mcp-servers")
        self.assertTrue(by_slug["ok"])
        by_name = gw.tool_repo911(action="info", repo="wong2/awesome-mcp-servers")
        self.assertTrue(by_name["ok"])
        self.assertEqual(by_name["result"]["number"], 1)

    def test_ambiguous_bare_repo_name_is_refused_not_guessed(self):
        from brain import repo911_gateway as gw
        # two awesome-mcp-servers entries exist (#1 wong2, #2 appcypher)
        out = gw.tool_repo911(action="info", repo="awesome-mcp-servers")
        self.assertFalse(out["ok"])
        self.assertIn("ambiguous", out["error"])

    def test_gateway_never_raises_on_bad_input(self):
        from brain import repo911_gateway as gw
        for repo in (0, 912, "does-not-exist-anywhere", None):
            out = gw.tool_repo911(action="info", repo=repo if repo is not None else "")
            self.assertFalse(out["ok"])
            self.assertIn("error", out)
        self.assertFalse(gw.tool_repo911(action="no-such-action")["ok"])


class Repo911CoreTests(unittest.TestCase):
    def test_license_requires_evidence_not_invention(self):
        from brain import repo911_core as core
        lic = core.license_info(1)  # wong2 clone ships a real LICENSE file
        self.assertIn("declared", lic)
        self.assertIn(lic["source"], {"manifest", "clone", "upstream"})

    def test_unknown_selector_is_clean_error(self):
        from brain import repo911_core as core
        with self.assertRaises(core.Repo911Error):
            core.resolve("nope-not-a-repo")

    def test_approval_required_exception_type(self):
        from brain import repo911_core as core
        with self.assertRaises(core.ApprovalRequired):
            core.adapter(1).readme_approved(approved=False)


class Repo911CorrectionsTests(unittest.TestCase):
    """Verified upstream moves must be in the manifest, and dead repos flagged."""

    def setUp(self):
        self.rows = {r["number"]: r for r in json.loads(MANIFEST.read_text(encoding="utf-8"))}

    def test_verified_moves_applied(self):
        self.assertEqual(self.rows[13]["url"],
                         "https://github.com/ai4s-research/awesome-ai-for-science")
        self.assertEqual(self.rows[75]["url"],
                         "https://github.com/qosf/awesome-quantum-software")
        self.assertEqual(self.rows[302]["url"],
                         "https://github.com/snes9xgit/snes9x")
        for num in (13, 75, 302):
            self.assertTrue(self.rows[num]["correction"])
            self.assertTrue(self.rows[num]["original_url"].startswith("https://github.com/"))

    def test_dead_upstreams_are_flagged_not_substituted(self):
        gone = {74, 99, 619, 728, 729, 730}
        for num in gone:
            self.assertTrue(self.rows[num]["upstream_gone"],
                            f"#{num} must be flagged upstream_gone")
            self.assertEqual(self.rows[num]["url"], self.rows[num]["original_url"],
                             f"#{num} must NOT get a guessed substitute")

    def test_adapter_reports_gone_state(self):
        from brain.repo911_gateway import tool_repo911
        out = tool_repo911(action="info", repo=74)
        self.assertTrue(out["ok"])
        self.assertIn("404", out["result"]["upstream_gone"])


class Repo911KnowledgeIndexTests(unittest.TestCase):
    def test_search_all_needs_approval(self):
        from brain import repo911_core as core
        with self.assertRaises(core.ApprovalRequired):
            core.search_all(approved=False, query="rag")

    def test_search_all_needs_query(self):
        from brain import repo911_core as core
        with self.assertRaises(core.Repo911Error):
            core.search_all(approved=True, query="")

    def test_search_all_runs_offline_and_attributes_repo(self):
        from brain import repo911_core as core
        out = core.search_all(approved=True, query="vector", limit=5, max_repos=60)
        self.assertIn("source", out)
        self.assertIn(out["source"], {"index", "live-scan"})
        for hit in out["results"]:
            self.assertIn("repo_number", hit)
            self.assertTrue(hit["url"].startswith("http"))

    def test_index_stats_reports_shape(self):
        from brain import repo911_core as core
        stats = core.index_stats()
        self.assertIn("repos_indexed", stats)
        self.assertIn("entries_total", stats)
        self.assertIsInstance(stats["entries_total"], int)


class Repo911CloneStoreTests(unittest.TestCase):
    def test_multi_root_resolution_order(self):
        from brain import repo911_core as core
        roots = core._clone_roots()  # noqa: SLF001
        self.assertTrue(roots, "at least one clone store must be configured")
        self.assertTrue(all(isinstance(r, type(roots[0])) for r in roots))

    def test_env_override_wins(self):
        from brain import repo911_core as core
        before = core._clone_roots()  # noqa: SLF001
        os.environ["OKTIMAS_REPO911_CLONE_ROOT"] = "X:/custom_store"
        try:
            after = core._clone_roots()  # noqa: SLF001
            self.assertEqual(str(after[0]).lower(), "x:\\custom_store")
        finally:
            os.environ.pop("OKTIMAS_REPO911_CLONE_ROOT", None)
        self.assertEqual(core._clone_roots(), before)  # noqa: SLF001


class Repo911CapabilityTests(unittest.TestCase):
    """Capability claims must be measured and evidence-backed, never assumed."""

    def test_summary_shape(self):
        from brain import repo911_core as core
        cap = core.capability("")
        self.assertIn("scanned", cap)
        self.assertIn("by_level", cap)
        self.assertIsInstance(cap["by_level"], dict)

    def test_per_repo_level_is_valid(self):
        from brain import repo911_core as core
        allowed = {"runnable", "index", "documented", "source-only",
                   "metadata-only", "upstream-gone", "unknown"}
        for number in (1, 3, 74, 302):
            row = core.capability(number)
            self.assertEqual(row["number"], number)
            self.assertIn(row["level"], allowed)

    def test_runnable_claims_carry_evidence(self):
        from brain import repo911_core as core
        for row in core.capability_map().values():
            if row.get("level") == "runnable":
                self.assertTrue(row.get("evidence"),
                                f"#{row['number']} claims runnable without evidence")
                self.assertTrue(row.get("entry_points") or row.get("python_module"),
                                f"#{row['number']} runnable but no entry point recorded")

    def test_no_stdlib_false_positives(self):
        from brain import repo911_core as core
        banned = {"types", "enum", "api", "tools", "locale", "main",
                  "templates", "lib", "src", "utils", "tests"}
        for row in core.capability_map().values():
            self.assertNotIn((row.get("python_module") or "").lower(), banned)

    def test_gateway_exposes_capability(self):
        from brain.repo911_gateway import tool_repo911
        summary = tool_repo911(action="capability")
        self.assertTrue(summary["ok"])
        self.assertIn("by_level", summary["result"])
        one = tool_repo911(action="capability", repo=549)
        self.assertTrue(one["ok"])
        self.assertEqual(one["result"]["number"], 549)


class Repo911CIGateTests(unittest.TestCase):
    """The CI gate must pass — otherwise the fleet has drifted."""

    def test_ci_check_is_green(self):
        import subprocess
        import sys
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "repo911_refresh.py"), "--check"],
            cwd=str(ROOT), capture_output=True, text=True, timeout=180)
        self.assertEqual(proc.returncode, 0,
                         f"CI gate failed:\n{proc.stdout}\n{proc.stderr}")
        self.assertIn("repo911 CI: OK", proc.stdout)


class Repo911TarballStoreTests(unittest.TestCase):
    """Full source archives on the 15 GB CloudStore drives (read without extract)."""

    def _make_tar(self, tmpdir):
        import io
        import tarfile
        path = Path(tmpdir) / "demo__repo.tar.gz"
        buf = io.BytesIO(b"# Demo\n- [Tool](https://example.com/tool)\n")
        with tarfile.open(path, "w:gz") as tf:
            info = tarfile.TarInfo("demo-repo-abc123/README.md")
            info.size = len(buf.getvalue())
            tf.addfile(info, io.BytesIO(buf.getvalue()))
            blob = b"MIT License\n"
            info2 = tarfile.TarInfo("demo-repo-abc123/LICENSE")
            info2.size = len(blob)
            tf.addfile(info2, io.BytesIO(blob))
        return path

    def test_tar_readme_reads_without_extraction(self):
        import tempfile
        from brain import repo911_core as core
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_tar(tmp)
            text, name = core._tar_readme_text(path)
            self.assertIn("Demo", text)
            self.assertEqual(name, "README.md")
            self.assertIn("example.com/tool", text)

    def test_tar_readme_clean_on_junk(self):
        import tempfile
        from brain import repo911_core as core
        with tempfile.TemporaryDirectory() as tmp:
            junk = Path(tmp) / "junk.tar.gz"
            junk.write_bytes(b"not a tarball")
            self.assertEqual(core._tar_readme_text(junk), ("", ""))

    def test_tarball_info_shape(self):
        from brain import repo911_core as core
        info = core.tarball_info(1)
        for key in ("number", "ledger", "present", "bytes", "path", "sha256"):
            self.assertIn(key, info)
        self.assertEqual(info["number"], 1)

    def test_tarball_ledger_is_a_dict(self):
        from brain import repo911_core as core
        self.assertIsInstance(core.tarball_ledger(), dict)

    def test_tarball_root_files_and_file_text(self):
        import sys
        import tempfile
        from brain import repo911_core as core
        with tempfile.TemporaryDirectory() as tmp:
            import io
            import tarfile
            path = Path(tmp) / "demo__repo.tar.gz"
            with tarfile.open(path, "w:gz") as tf:
                for name, data in (("demo-abc/pyproject.toml",
                                    b'[project]\nname = "demo"\nrequires-python = ">=3.9"\n'),
                                   ("demo-abc/README.md", b"# Demo\n")):
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    tf.addfile(info, io.BytesIO(data))
            # point the core at this fake store through the env override
            import os
            old = os.environ.get("OKTIMAS_REPO911_TARBALL_ROOT")
            os.environ["OKTIMAS_REPO911_TARBALL_ROOT"] = tmp
            try:
                core._tarball_root_cache = None  # noqa: SLF001 - test reset
                core._tarball_ledger_cache = {  # noqa: SLF001
                    "1": {"number": 1, "file": path.name, "bytes": path.stat().st_size}}
                files = core.tarball_root_files(1)
                self.assertIn("pyproject.toml", files)
                self.assertIn("README.md", files)
                text = core.tarball_file_text(1, "pyproject.toml")
                self.assertIn("requires-python", text)
                self.assertEqual(core.tarball_file_text(1, "missing.toml"), "")
            finally:
                core._tarball_root_cache = None  # noqa: SLF001
                core._tarball_ledger_cache = None  # noqa: SLF001
                if old is None:
                    os.environ.pop("OKTIMAS_REPO911_TARBALL_ROOT", None)
                else:
                    os.environ["OKTIMAS_REPO911_TARBALL_ROOT"] = old

    def test_gateway_tarball_action(self):
        from brain.repo911_gateway import tool_repo911
        summary = tool_repo911(action="tarball")
        self.assertTrue(summary["ok"])
        self.assertIn("present", summary["result"])
        one = tool_repo911(action="tarball", repo=17)
        self.assertTrue(one["ok"])
        self.assertIn("root_files", one["result"])

    def test_license_text_classifier(self):
        from brain import repo911_core as core
        self.assertEqual(core.classify_license_text(
            "MIT License\n\nPermission is hereby granted, free of charge, to any person"),
            "MIT")
        self.assertEqual(core.classify_license_text(
            "Apache License\nVersion 2.0, January 2004"), "Apache-2.0")
        self.assertEqual(core.classify_license_text(
            "GNU GENERAL PUBLIC LICENSE\nVersion 3, 29 June 2007"), "GPL-3.0")
        self.assertEqual(core.classify_license_text("all rights reserved, custom"), "")
        self.assertEqual(core.classify_license_text(""), "")

    def test_tarball_license_text_reads_from_archive(self):
        import io
        import os
        import tarfile
        import tempfile
        from brain import repo911_core as core
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo__repo.tar.gz"
            data = b"MIT License\n\nPermission is hereby granted, free of charge\n"
            with tarfile.open(path, "w:gz") as tf:
                info = tarfile.TarInfo("demo-abc/LICENSE")
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
            old = os.environ.get("OKTIMAS_REPO911_TARBALL_ROOT")
            os.environ["OKTIMAS_REPO911_TARBALL_ROOT"] = tmp
            try:
                core._tarball_root_cache = None  # noqa: SLF001
                core._tarball_ledger_cache = {  # noqa: SLF001
                    "1": {"number": 1, "file": path.name, "bytes": path.stat().st_size}}
                text, name = core.tarball_license_text(1)
                self.assertIn("MIT License", text)
                self.assertEqual(name, "LICENSE")
                self.assertEqual(core.classify_license_text(text), "MIT")
            finally:
                core._tarball_root_cache = None  # noqa: SLF001
                core._tarball_ledger_cache = None  # noqa: SLF001
                if old is None:
                    os.environ.pop("OKTIMAS_REPO911_TARBALL_ROOT", None)
                else:
                    os.environ["OKTIMAS_REPO911_TARBALL_ROOT"] = old

    def test_unknown_selector_raises(self):
        from brain import repo911_core as core
        with self.assertRaises(core.Repo911Error):
            core.tarball_info("no-such-repo-xyz")


if __name__ == "__main__":
    unittest.main()
