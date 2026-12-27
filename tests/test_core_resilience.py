"""Core resilience tests — "agent kabhi import par na mare" invariant.

Ye tests us guarantee ko lock karte hain jo 2026-11-28 audit me add hui thi:
koi bhi optional integration fail ho, OKTIMAS ka core chalta rahe, aur failure
chhupi na rahe (ledger + doctor me dikhe).
"""
import json
import os
import sys
import tempfile
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from brain import safe_import as si  # noqa: E402


class SafeImportTests(unittest.TestCase):
    def test_missing_module_returns_stub_not_crash(self):
        name = "brain.__definitely_not_a_module__"
        sys.modules.pop(name, None)
        mod, failure = si.safe_import(name)
        self.assertIsNotNone(mod)
        self.assertTrue(getattr(mod, "_oktimas_stub", False))
        self.assertIsNotNone(failure)
        # stub callable honest jawab deta hai, raise nahi karta
        result = mod.any_function(1, 2)
        self.assertFalse(result["ok"])
        self.assertIn("unavailable", result["reason"])

    def test_failure_is_recorded_in_memory(self):
        name = "brain.__another_missing_module__"
        sys.modules.pop(name, None)
        before = len(si.failures())
        si.safe_import(name)
        self.assertGreaterEqual(len(si.failures()), before + 1)
        self.assertTrue(any(f.module == name for f in si.failures()))

    def test_failure_ledger_file_written(self):
        name = "brain.__ledger_probe_module__"
        sys.modules.pop(name, None)
        si.safe_import(name)
        ledger = os.path.join(BASE, "brain", "data", "import_failures.json")
        self.assertTrue(os.path.isfile(ledger), "ledger file missing")
        with open(ledger, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
        self.assertTrue(any(e.get("module") == name for e in data[-50:]))

    def test_strict_mode_raises_instead_of_stubbing(self):
        name = "brain.__strict_probe_module__"
        sys.modules.pop(name, None)
        os.environ["OKTIMAS_STRICT_IMPORTS"] = "1"
        try:
            with self.assertRaises(Exception):
                si.safe_import(name)
        finally:
            os.environ.pop("OKTIMAS_STRICT_IMPORTS", None)
            sys.modules.pop(name, None)

    def test_healthy_module_imports_normally(self):
        mod, failure = si.safe_import("brain.safe_import")
        self.assertIsNone(failure)
        self.assertTrue(hasattr(mod, "safe_import"))

    def test_lazy_bind_defers_and_resolves(self):
        (strict, ) = si.lazy_bind("brain.safe_import", ("strict_mode",))
        self.assertTrue(callable(strict))
        self.assertIn(strict(), (True, False))

    def test_lazy_bind_missing_module_returns_stub_dict(self):
        (fn, ) = si.lazy_bind("brain.__lazy_missing__", ("do_it",))
        out = fn()
        self.assertFalse(out["ok"])

    def test_modules_imported_by_finds_registry_deps(self):
        mods = si.modules_imported_by(os.path.join(BASE, "brain", "tool_registry.py"))
        # module-level imports hi (function ke andar wale lazy hain) — 2026-11-28
        self.assertGreater(len(mods), 50)
        self.assertTrue(any(m.startswith("brain.") for m in mods))
        self.assertTrue(any(m.startswith("tools.") for m in mods))
        self.assertEqual(len(mods), len(set(mods)), "duplicate module entries")

    def test_modules_imported_by_includes_lazy_bind_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "registry_probe.py")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("from brain.safe_import import lazy_bind\n"
                         "(a, b) = lazy_bind('brain.demo_integration', ('a', 'b'))\n")
            mods = si.modules_imported_by(path)
            self.assertIn("brain.demo_integration", mods)

    def test_preload_map_can_exclude_lazy_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "registry_probe.py")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("from brain.safe_import import lazy_bind\n"
                         "(a, b) = lazy_bind('brain.demo_integration', ('a', 'b'))\n")
            eager = si.imports_with_names(path, include_lazy=False)
            self.assertNotIn("brain.demo_integration", eager)
            self.assertIn("brain.demo_integration", si.imports_with_names(path))


class RegistryInvariantTests(unittest.TestCase):
    """Asli registry — 543 tools, aur import failure kabhi fatal nahi."""

    def test_registry_imports_and_exposes_tools(self):
        from brain.tool_registry import TOOLS, get_tools_description, run_tool
        self.assertGreater(len(TOOLS), 400, "tool registry unexpectedly small")
        for name in ("pc_screenshot", "browser_open"):
            if name in TOOLS:
                self.assertIn("func", TOOLS[name])
        desc = get_tools_description()
        self.assertGreater(len(desc), 1000)
        self.assertIsNotNone(run_tool("this_tool_does_not_exist"))

    def test_tool_specs_have_required_keys(self):
        from brain.tool_registry import TOOLS
        bad = [k for k, v in TOOLS.items()
               if not isinstance(v, dict) or "func" not in v or "params" not in v or "desc" not in v]
        self.assertEqual(bad, [], f"malformed tool specs: {bad[:10]}")

    def test_signature_repair_does_not_resolve_lazy_callables(self):
        import brain.tool_registry as tr

        (lazy_fn, ) = si.lazy_bind("brain.__signature_probe_module__", ("do_it",))
        spec = {"func": lazy_fn, "params": ["op", "stale"], "desc": "probe"}
        calls = {"n": 0}
        original = tr.inspect.signature

        def forbidden_signature(value):
            calls["n"] += 1
            raise AssertionError("inspect.signature resolved a lazy binding at boot")

        tr.inspect.signature = forbidden_signature
        try:
            tr.repair_registry_signatures({"probe": spec})
        finally:
            tr.inspect.signature = original

        self.assertEqual(calls["n"], 0)
        self.assertEqual(spec["params"], ["op", "stale"])
        self.assertIsNone(lazy_fn._state["fn"])

    def test_nested_integration_funcs_are_deferred(self):
        import brain.tool_registry as tr

        source_path = os.path.join(BASE, "brain", "tool_registry.py")
        with open(source_path, encoding="utf-8") as fh:
            source = fh.read()
        self.assertNotIn('"func": _integration_dispatch(', source)
        nested = tr.TOOLS["mcp_servers"]["servers"]
        for name in ("github", "notion", "google_drive"):
            self.assertTrue(callable(nested[name]["func"]))


class PartialModuleTests(unittest.TestCase):
    """Adhoore module (import hota hai magar names missing) core ko na tode."""

    def test_shim_serves_stub_for_missing_name(self):
        import types

        real = types.ModuleType("brain.__shim_probe__")
        real.existing = lambda: "real"
        shim = si._shim_module(real, ["ghost"], "brain.__shim_probe__")
        self.assertEqual(shim.existing(), "real")
        out = shim.ghost()
        self.assertFalse(out["ok"])
        self.assertIn("missing", out["reason"] + out["error"])

    def test_verify_names_reports_missing(self):
        import sys as _sys
        import types

        name = "brain.__verify_probe__"
        mod = types.ModuleType(name)
        mod.present = 1
        _sys.modules[name] = mod
        try:
            self.assertEqual(si.verify_names(name, ["present"]), [])
            self.assertEqual(si.verify_names(name, ["absent"]), ["absent"])
        finally:
            _sys.modules.pop(name, None)

    def test_undefined_module_names_detects_unbound(self):
        import tempfile

        src = (
            "import os\n"
            "def ok():\n    return os.getcwd()\n"
            "VALUE = missing_helper()\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as fh:
            fh.write(src)
            path = fh.name
        try:
            names = si.undefined_module_names(path)
            self.assertIn("missing_helper", names)
            self.assertNotIn("os", names)
        finally:
            os.unlink(path)

    def test_guess_module_for_name(self):
        mods = ["brain.invoiceninja_integration", "brain.firefly_integration"]
        self.assertEqual(
            si.guess_module_for_name("invoiceninja_create_product", mods),
            "brain.invoiceninja_integration")


class DoctorTests(unittest.TestCase):
    def test_doctor_report_shape(self):
        from brain import doctor
        report = doctor.run(deep=False)
        self.assertIn("ok", report)
        self.assertIn("checks", report)
        self.assertTrue(report["checks"])
        for check in report["checks"]:
            self.assertIn("name", check)
            self.assertIn("ok", check)
        self.assertIn("OKTIMAS DOCTOR", doctor.render(report))

    def test_doctor_flags_critical_files(self):
        from brain import doctor
        checks = doctor.check_critical_files()
        names = {c["name"] for c in checks}
        self.assertIn("file:main.py", names)
        self.assertIn("file:brain/tool_registry.py", names)


if __name__ == "__main__":
    unittest.main()
