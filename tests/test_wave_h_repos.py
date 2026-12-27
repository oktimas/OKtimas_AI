"""Wave H repo bridges: structure, honest availability, no duplicate repos."""

import os
import unittest

from brain import wave_repos_h as W

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN = os.path.join(BASE, "brain")

# Purani waves ke registries (duplicate repo check ke liye).
OLD_WAVES = [
    "brain.wave_repos",
    "brain.wave_repos_c",
    "brain.wave_repos_d",
    "brain.wave_repos_e",
    "brain.wave_repos_f",
    "brain.wave_repos_g",
]


class WaveHRegistryTests(unittest.TestCase):
    def test_registry_size(self):
        self.assertEqual(len(W.REGISTRY), 88)

    def test_numbers_unique_and_sequential(self):
        nums = sorted(m["num"] for m in W.REGISTRY.values())
        self.assertEqual(nums, list(range(1, 89)))

    def test_every_slug_has_bridge_file(self):
        missing = [s for s in W.REGISTRY
                   if not os.path.exists(os.path.join(BRAIN, s + "_integration.py"))]
        self.assertEqual(missing, [])

    def test_every_entry_has_repo_and_license(self):
        for slug, meta in W.REGISTRY.items():
            self.assertTrue(meta["repo"].startswith("https://github.com/"), slug)
            self.assertTrue(meta["license"], slug)
            self.assertIn(meta["kind"], ("py", "api"), slug)

    def test_py_entries_have_package(self):
        for slug, meta in W.REGISTRY.items():
            if meta["kind"] == "py":
                self.assertTrue(meta["package"], slug)

    def test_no_repo_duplicates_with_older_waves(self):
        import importlib
        seen = set()
        for rel in OLD_WAVES:
            try:
                mod = importlib.import_module(rel)
            except Exception:  # noqa: BLE001
                continue
            for meta in (getattr(mod, "REGISTRY", {}) or {}).values():
                repo = str(meta.get("repo", "")).lower().rstrip("/")
                if repo:
                    seen.add(repo)
        clashes = [s for s, m in W.REGISTRY.items() if m["repo"].lower().rstrip("/") in seen]
        self.assertEqual(clashes, [])


class WaveHBridgeTests(unittest.TestCase):
    def test_dispatch_info_missing_slug_is_honest(self):
        r = W.dispatch("no_such_repo_slug")
        self.assertFalse(r["ok"])

    def test_dispatch_info_returns_meta(self):
        slug = "chatarena"
        r = W.dispatch(slug, op="info")
        self.assertEqual(r.get("name"), slug)
        self.assertIn("available", r)

    def test_memory_roundtrip(self):
        slug = "chatarena"
        W.dispatch(slug, op="add", text="wave H bridge test note")
        rows = W.dispatch(slug, op="search", query="wave H bridge test")
        self.assertTrue(rows["ok"])

    def test_stack_summary_counts(self):
        s = W.stack_summary()
        self.assertEqual(s["total"], 88)
        self.assertEqual(s["python_packages"] + s["service_adapters"], 88)

    def test_wave_repo_tools_are_lazy(self):
        tools = W.wave_repo_tools()
        self.assertEqual(len(tools), 88)
        spec = tools["chatarena"]
        self.assertEqual(spec["params"][0], "op")
        self.assertTrue(callable(spec["func"]))


if __name__ == "__main__":
    unittest.main()
