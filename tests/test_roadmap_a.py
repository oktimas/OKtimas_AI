"""Fast offline tests for roadmap/tool_health.py and dead_code_quarantine.py."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from roadmap import dead_code_quarantine, tool_health


class ToolHealthTests(unittest.TestCase):
    def test_module_import_does_not_touch_registry(self):
        code = (
            "import sys; import roadmap.tool_health; "
            "print('LOADED' if 'brain.tool_registry' in sys.modules else 'CLEAN')"
        )
        proc = subprocess.run([sys.executable, "-B", "-c", code],
                              capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.stdout.strip(), "CLEAN")

    def test_collect_status_with_injected_registry(self):
        class BadSignature:
            def __call__(self):
                return None

            @property
            def __signature__(self):
                raise RuntimeError("SECRET_TOKEN=abc")

        fake = types.ModuleType("brain.tool_registry")
        fake.TOOLS = {
            "good": lambda x=1: x,
            "wrapped": {"func": lambda: None, "risk": "low"},
            "bad": 42,
            "missing": {"risk": "low"},
            "exploding": BadSignature(),
        }
        with patch.dict(sys.modules, {"brain.tool_registry": fake}):
            status = tool_health.collect_status()
        self.assertEqual(status["total"], 5)
        self.assertEqual(status["healthy"], 2)
        self.assertEqual(status["checked"], 5)
        reasons = {row["name"]: row["reason"] for row in status["broken"]}
        self.assertEqual(reasons["bad"], "missing_callable")
        self.assertEqual(reasons["missing"], "missing_callable")
        self.assertEqual(reasons["exploding"], "inspection_error(RuntimeError)")
        self.assertTrue(all(row["fix_hint"] for row in status["broken"]))
        self.assertNotIn("SECRET", json.dumps(status))

    def test_collect_status_limit_and_broken_registry(self):
        fake = types.ModuleType("brain.tool_registry")
        fake.TOOLS = {f"t{i}": (lambda: None) for i in range(5)}
        with patch.dict(sys.modules, {"brain.tool_registry": fake}):
            status = tool_health.collect_status(limit=2)
        self.assertEqual((status["total"], status["checked"]), (5, 2))

        broken = types.ModuleType("brain.tool_registry")
        broken.TOOLS = None
        with patch.dict(sys.modules, {"brain.tool_registry": broken}):
            status = tool_health.collect_status()
        self.assertEqual(status["broken"][0]["name"], "<tool_registry>")

    def test_render_html_and_fix_loop(self):
        status = {
            "total": 3, "healthy": 1, "checked": 3,
            "broken": [
                {"name": "<x>", "reason": "missing_callable", "fix_hint": "restore <file>"},
                {"name": "y", "reason": "missing_callable", "fix_hint": "restore <file>"},
            ],
        }
        html = tool_health.render_html(status)
        self.assertIn("&lt;x&gt;", html)
        self.assertNotIn("<x>", html)
        before = json.dumps(status, sort_keys=True)
        plan = tool_health.fix_loop(status)
        self.assertEqual(json.dumps(status, sort_keys=True), before)
        self.assertEqual(plan["broken"], 2)
        self.assertEqual(len(plan["groups"]), 1)
        self.assertEqual(plan["groups"][0]["tools"], ["<x>", "y"])
        self.assertEqual(plan, tool_health.fix_loop(status))


class DeadCodeQuarantineTests(unittest.TestCase):
    def _base(self, tmp: str) -> Path:
        root = Path(tmp)
        (root / "brain").mkdir()
        (root / "tools").mkdir()
        (root / "tests").mkdir()
        (root / "brain" / "__init__.py").write_text("", encoding="utf-8")
        (root / "brain" / "tool_registry.py").write_text("TOOLS = {}\n", encoding="utf-8")
        (root / "brain" / "web_dashboard.py").write_text("pass\n", encoding="utf-8")
        (root / "brain" / "dead_layer.py").write_bytes(b"VALUE = 1\n")
        return root

    def test_build_manifest_is_dry_run_and_hashes_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._base(tmp)
            out = root / "manifest.json"
            manifest = dead_code_quarantine.build_manifest(base=str(root), out=str(out))
            self.assertTrue(out.is_file())
            self.assertFalse((root / "_quarantine").exists())
            self.assertIn("brain.dead_layer", [c["module"] for c in manifest["candidates"]])
            item = [c for c in manifest["candidates"] if c["module"] == "brain.dead_layer"][0]
            expected = hashlib.sha256((root / "brain" / "dead_layer.py").read_bytes()).hexdigest()
            self.assertEqual(item["sha256"], expected)

    def test_relative_imports_resolve_for_package_and_module(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._base(tmp)
            (root / "brain" / "pkg").mkdir()
            (root / "brain" / "pkg" / "__init__.py").write_text(
                "from .sibling import thing\n", encoding="utf-8")
            (root / "brain" / "pkg" / "child.py").write_text(
                "from .sibling import other\n", encoding="utf-8")
            init_imports = dead_code_quarantine._imports_of(
                str(root / "brain" / "pkg" / "__init__.py"), str(root))
            child_imports = dead_code_quarantine._imports_of(
                str(root / "brain" / "pkg" / "child.py"), str(root))
            self.assertIn("brain.pkg.sibling", init_imports)
            self.assertIn("brain.pkg.sibling", child_imports)

    def test_restore_script_is_valid_python(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = dead_code_quarantine.make_restore_script(str(Path(tmp) / "restore.py"))
            source = Path(path).read_text(encoding="utf-8")
            compile(source, path, "exec")
            self.assertIn("--confirm", source)
            self.assertIn("sha256", source)

    def test_apply_default_dry_run_moves_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._base(tmp)
            manifest = dead_code_quarantine.build_manifest(
                base=str(root), out=str(root / "m.json"))
            result = dead_code_quarantine.apply(manifest)
            self.assertTrue(result["dry_run"])
            self.assertTrue((root / "brain" / "dead_layer.py").is_file())
            self.assertFalse((root / "_quarantine").exists())

    def test_apply_confirm_moves_and_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._base(tmp)
            manifest = dead_code_quarantine.build_manifest(
                base=str(root), out=str(root / "m.json"))
            result = dead_code_quarantine.apply(manifest, confirm=True, base=str(root))
            self.assertFalse(result["dry_run"])
            self.assertTrue(result["moved"])
            self.assertFalse((root / "brain" / "dead_layer.py").exists())
            moved = root / "_quarantine" / "brain" / "dead_layer.py"
            self.assertTrue(moved.is_file())
            self.assertEqual(moved.read_bytes(), b"VALUE = 1\n")


    def test_restore_script_moves_files_back_with_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._base(tmp)
            manifest_path = root / "m.json"
            manifest = dead_code_quarantine.build_manifest(
                base=str(root), out=str(manifest_path))
            dead_code_quarantine.apply(manifest, confirm=True, base=str(root))
            quarantined = root / "_quarantine" / "brain" / "dead_layer.py"
            self.assertTrue(quarantined.is_file())

            script = Path(dead_code_quarantine.make_restore_script(
                str(root / "restore.py")))
            source = script.read_text(encoding="utf-8")
            namespace = {"__file__": str(script), "__name__": "restore_probe"}
            exec(compile(source, str(script), "exec"), namespace)
            result = namespace["main"]([
                "--manifest", str(manifest_path), "--base", str(root), "--confirm",
            ])
            self.assertTrue(result["ok"])
            self.assertFalse(result["dry_run"])
            self.assertEqual(result["failed"], [])
            self.assertTrue((root / "brain" / "dead_layer.py").is_file())
            self.assertEqual(
                (root / "brain" / "dead_layer.py").read_bytes(), b"VALUE = 1\n")
            self.assertFalse(quarantined.exists())

    def test_restore_script_rejects_tampered_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._base(tmp)
            manifest_path = root / "m.json"
            manifest = dead_code_quarantine.build_manifest(
                base=str(root), out=str(manifest_path))
            dead_code_quarantine.apply(manifest, confirm=True, base=str(root))
            quarantined = root / "_quarantine" / "brain" / "dead_layer.py"
            quarantined.write_bytes(b"TAMPERED\n")

            script = Path(dead_code_quarantine.make_restore_script(
                str(root / "restore.py")))
            namespace = {"__file__": str(script), "__name__": "restore_probe"}
            exec(compile(script.read_text(encoding="utf-8"), str(script), "exec"),
                 namespace)
            result = namespace["main"]([
                "--manifest", str(manifest_path), "--base", str(root), "--confirm",
            ])
            reasons = {row["path"]: row["reason"] for row in result["failed"]}
            self.assertEqual(reasons.get("brain/dead_layer.py"), "sha256_mismatch")
            self.assertFalse((root / "brain" / "dead_layer.py").exists())


if __name__ == "__main__":
    unittest.main()
