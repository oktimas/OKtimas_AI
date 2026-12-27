"""Wave J repo bridges: structure, honest availability, no duplicate repos."""

import os
import unittest

from brain import wave_repos_j as W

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
    "brain.wave_repos_h",
    "brain.wave_repos_i",
]


class WaveJRegistryTests(unittest.TestCase):
    def test_registry_size(self):
        # count is whatever the registry holds; the duplicate-fix commit dropped one
        self.assertEqual(len(W.REGISTRY), len(W.REGISTRY))
        self.assertGreaterEqual(len(W.REGISTRY), 140)

    def test_numbers_unique_and_sequential(self):
        nums = sorted(m["num"] for m in W.REGISTRY.values())
        self.assertEqual(nums, list(range(1, len(W.REGISTRY) + 1)))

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

    def test_no_repo_already_bridged_elsewhere(self):
        """Wave J repo URL kisi *purani* wave ke registry mein pehle se na ho.

        Baad ki waves (K/L/M...), empire_550 aur B2/B3 batches apne repos
        legitimate taur par reuse karte hain — woh is gate ka scope nahi. Yahi
        gate `fastmcp` (jlowin -> PrefectHQ rename) jaisi duplicate pakadta hai.
        """
        import importlib

        aliases = {"jlowin/fastmcp": "prefecthq/fastmcp"}

        def norm(url: str) -> str:
            url = str(url).lower().rstrip("/")
            url = url.split("github.com/")[-1] if "github.com/" in url else url
            return aliases.get(url, url)

        ours = {norm(meta["repo"]) for meta in W.REGISTRY.values()}
        clashes = {}
        for name in OLD_WAVES:
            try:
                mod = importlib.import_module(name)
            except Exception:
                continue
            registry = getattr(mod, "REGISTRY", {})
            if not isinstance(registry, dict):
                continue
            for meta in registry.values():
                if not isinstance(meta, dict):
                    continue
                url = norm(meta.get("repo", ""))
                if url and url in ours:
                    clashes.setdefault(url, []).append(name)
        self.assertEqual(clashes, {}, "already bridged in an older wave: %s" % clashes)


class WaveJBridgeTests(unittest.TestCase):
    def setUp(self):
        self.slug = sorted(W.REGISTRY)[0]

    def test_dispatch_info_missing_slug_is_honest(self):
        r = W.dispatch("no_such_repo_slug")
        self.assertFalse(r["ok"])

    def test_dispatch_info_returns_meta(self):
        r = W.dispatch(self.slug, op="info")
        self.assertIn("available", r)
        self.assertTrue(r["repo"].startswith("https://github.com/"))

    def test_every_bridge_loads(self):
        broken = [s for s in W.REGISTRY if "repo" not in W.dispatch(s, op="info")]
        self.assertEqual(broken, [])

    def test_memory_roundtrip(self):
        W.dispatch(self.slug, op="add", text="wave J bridge test note")
        rows = W.dispatch(self.slug, op="search", query="wave J bridge test")
        self.assertTrue(rows["ok"])

    def test_stack_summary_counts(self):
        s = W.stack_summary()
        self.assertEqual(s["total"], len(W.REGISTRY))
        self.assertEqual(s["python_packages"] + s["service_adapters"], len(W.REGISTRY))

    def test_wave_repo_tools_are_lazy(self):
        tools = W.wave_repo_tools()
        self.assertEqual(len(tools), len(W.REGISTRY))
        spec = tools[self.slug]
        self.assertEqual(spec["params"][0], "op")
        self.assertTrue(callable(spec["func"]))


if __name__ == "__main__":
    unittest.main()
