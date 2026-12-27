# -*- coding: utf-8 -*-
"""Galaxy mission tests — 890-repo list ka manifest, catalog, engine, registry.

Ye tests network par nahi jaate (sirf local data + code). Mission ki
contract-level sachai check karte hain:
  * manifest 890 entries, ids 1..890, koi duplicate nahi
  * 583 repo SPECs, required fields, license policy coherent
  * engine ops (info/probe/guide/locate/spec) honest jawab dete hain
  * registry me har galaxy tool mojood + callable + params signature match
"""
import inspect
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.galaxy import base, licenses, tools  # noqa: E402
from scripts.galaxy import manifest as mf  # noqa: E402


class ManifestTests(unittest.TestCase):
    def test_manifest_is_complete(self):
        rows = mf.load_entries()
        self.assertEqual(len(rows), 890)
        self.assertEqual(mf.verify(rows), [])

    def test_manifest_kinds(self):
        rows = mf.load_entries()
        kinds = {r["kind"] for r in rows}
        self.assertLessEqual(kinds, {"repo", "skip", "org", "builtin"})
        repo = [r for r in rows if r["kind"] == "repo"]
        self.assertEqual(len(repo), 583)
        for r in repo:
            self.assertTrue(r["url"].startswith("http"), r["id"])
            self.assertTrue(r["slug"], r["id"])
            self.assertTrue(r["category"], r["id"])


class LicensePolicyTests(unittest.TestCase):
    def test_permissive_allows_vendor(self):
        pol = licenses.classify("MIT")
        self.assertEqual(pol["family"], "permissive")
        self.assertTrue(pol["copy_ok"])

    def test_copyleft_wrapper_only(self):
        for spdx in ("GPL-3.0", "AGPL-3.0", "LGPL-2.1"):
            pol = licenses.classify(spdx)
            self.assertEqual(pol["policy"], "wrapper-only", spdx)
            self.assertFalse(pol["copy_ok"], spdx)

    def test_unknown_is_reference_only(self):
        for spdx in ("", None, "NOASSERTION", "Proprietary"):
            self.assertEqual(licenses.classify(spdx)["policy"], "reference-only", spdx)

    def test_attribution_always_names_upstream(self):
        text = licenses.attribution("Foo", "https://github.com/a/foo", "MIT")
        self.assertIn("Foo", text)
        self.assertIn("https://github.com/a/foo", text)
        self.assertIn("MIT", text)


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specs = base.list_specs()
        cls.by_id = {s["id"]: s for s in cls.specs}

    def test_spec_count_matches_manifest(self):
        repo_ids = {r["id"] for r in mf.load_entries() if r["kind"] == "repo"}
        self.assertEqual(len(self.specs), len(repo_ids))
        self.assertEqual({s["id"] for s in self.specs}, repo_ids)

    def test_required_fields(self):
        required = ("id", "name", "url", "slug", "category", "license",
                    "license_policy", "platforms", "attribution", "safety")
        for spec in self.specs:
            for field in required:
                self.assertIn(field, spec, f"{spec['id']} missing {field}")
                if field not in ("platforms",):
                    self.assertTrue(spec[field] is not None, f"{spec['id']}.{field} None")

    def test_license_policy_never_claims_copy_on_copyleft(self):
        for spec in self.specs:
            fam = (spec.get("license_family") or "").lower()
            if fam == "copyleft":
                self.assertFalse(spec.get("copy_ok"), spec["id"])
                self.assertEqual(spec["license_policy"], "wrapper-only")

    def test_safety_is_tier0(self):
        for spec in self.specs:
            self.assertEqual(spec["safety"], "tier0-read-only", spec["id"])

    def test_curated_binaries_are_strings(self):
        for spec in self.specs:
            for b in spec.get("binaries") or []:
                self.assertIsInstance(b, str, spec["id"])
                self.assertTrue(b.strip(), spec["id"])


class EngineTests(unittest.TestCase):
    def test_info_shape(self):
        data = base.dispatch(1, "info")
        self.assertEqual(data["id"], 1)
        self.assertIn("Hyprland", data["url"])
        self.assertIn("license", data)
        self.assertIn("attribution", data)

    def test_probe_is_side_effect_free_and_honest(self):
        data = base.dispatch(30, "probe")
        self.assertIn(data["platform"], ("windows", "linux", "macos"))
        self.assertIsInstance(data["installed"], bool)
        self.assertIn("binaries", data)

    def test_guide_mentions_upstream_and_license(self):
        text = base.dispatch(103, "guide")
        self.assertIn("http", text)
        self.assertIn("lic", text)
        self.assertIn("aria2", text.lower())

    def test_locate_returns_repo_url(self):
        data = base.dispatch(2, "locate")
        self.assertIn("sway", data["url"])

    def test_spec_op_returns_spec(self):
        spec = base.dispatch(7, "spec")
        self.assertEqual(spec["id"], 7)

    def test_unknown_op_and_unknown_id_are_errors(self):
        self.assertIn("error", base.dispatch(1, "run-arbitrary"))
        self.assertIn("error", base.dispatch(999999, "info"))

    def test_summary_counts(self):
        s = base.summary()
        self.assertGreaterEqual(s["repos"], 583)
        self.assertTrue(s["categories"])


class Wave2PlanRunTests(unittest.TestCase):
    """Wave 2: plan = dry-run, run = approval-gated read-only verify."""

    def test_plan_is_dry_run_only(self):
        data = base.dispatch(30, "plan")  # systemd
        self.assertFalse(data["auto_executable"])
        self.assertIn("verify_commands", data)
        self.assertIn("install_hints", data)
        self.assertIn("host", data)

    def test_run_without_confirm_needs_approval(self):
        data = base.dispatch(30, "run", "")
        self.assertTrue(data["needs_approval"])
        self.assertIn("would_run", data)

    def test_run_confirm_without_env_still_needs_approval(self):
        os.environ.pop("OKTIMAS_GALAXY_ALLOW_RUN", None)
        data = base.dispatch(30, "run", "confirm please")
        self.assertTrue(data["needs_approval"])

    def test_run_unknown_binary_returns_no_crash(self):
        # aisa repo jiske binaries host par nahi (Hyprland on Windows)
        os.environ["OKTIMAS_GALAXY_ALLOW_RUN"] = "1"
        try:
            data = base.dispatch(1, "run", "confirm")
        finally:
            os.environ.pop("OKTIMAS_GALAXY_ALLOW_RUN", None)
        self.assertIn("ran", data)
        self.assertLessEqual(data["ran"], 6)


class RegistryBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specs = tools.tool_specs()

    def test_tool_per_repo(self):
        self.assertGreaterEqual(len(self.specs), 583)

    def test_tool_spec_contract(self):
        for name, spec in self.specs.items():
            self.assertTrue(name.startswith("galaxy_"), name)
            for key in ("func", "desc", "params"):
                self.assertIn(key, spec, name)
            self.assertTrue(callable(spec["func"]), name)
            self.assertEqual(spec["params"], ["op", "text"], name)
            sig = inspect.signature(spec["func"])
            accepted = {p.name for p in sig.parameters.values()}
            self.assertLessEqual(set(spec["params"]), accepted, name)

    def test_tool_call_returns_info(self):
        name = "galaxy_001_hyprland"
        self.assertIn(name, self.specs)
        out = self.specs[name]["func"]()
        self.assertEqual(out["id"], 1)
        self.assertIn("attribution", out)

    def test_tool_registry_contains_galaxy(self):
        from brain.tool_registry import TOOLS
        galaxy = [k for k in TOOLS if k.startswith("galaxy_")]
        self.assertGreaterEqual(len(galaxy), 583)
        spec = TOOLS["galaxy_030_systemd"]
        self.assertEqual(spec["params"], ["op", "text"])
        self.assertEqual(spec["func"](op="probe")["name"], "systemd")


if __name__ == "__main__":
    unittest.main(verbosity=2)
