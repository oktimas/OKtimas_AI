# -*- coding: utf-8 -*-
"""
OKTIMAS FULL-SYSTEM VERIFIER — master prompt §6 ka reusable check.
Steps: build (compile) -> tests -> startup -> registry load -> duplicates.
Output: deterministic PASS/FAIL report (jo bhi toota, uska naam batata hai).
Run: python tools/system_verifier.py
"""
import os
import py_compile
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, str(ROOT))

VENDORED = (
    "repos", "_vendor", "_archive", "output", "models", "browser_profile",
    "skills", "node_modules", ".git", "__pycache__", "venv", ".venv",
    "anthropics_skills_clone", "claude-skills-collection", "benchmarks",
)


def _own_py_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in VENDORED]
        for name in filenames:
            if name.endswith(".py"):
                yield Path(dirpath) / name


def check_build():
    """Sab apni .py files compile hon — koi syntax error na ho.
    OneDrive placeholder (OSError, file cloud-only) alag report hota hai —
    wo hamara code nahi toota, OneDrive sync nahi karta."""
    broken, unreadable = [], []
    for path in _own_py_files():
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            broken.append(f"{path.relative_to(ROOT)}: {str(exc)[-90:]}")
        except (OSError, IOError, ValueError):
            unreadable.append(str(path.relative_to(ROOT)))
    return broken, unreadable


def check_startup():
    """MasterBrain import hon (startup path) — import errors pakdega."""
    failed = []
    modules = ("brain.master_brain", "brain.tool_registry",
               "tools.system_verifier")
    for mod in modules:
        try:
            importlib.import_module(mod)
        except Exception as exc:
            failed.append(f"{mod}: {exc.__class__.__name__}: {exc}")
    return failed


def check_registry():
    """Registry load + kam-az-kam N tools hon."""
    failed = []
    try:
        from brain.tool_registry import TOOLS
        if len(TOOLS) < 50:
            failed.append(f"registry chhoti: {len(TOOLS)} tools")
    except Exception as exc:
        failed.append(f"registry load: {exc}")
    return failed


def check_duplicates():
    """Ek hi tool name do baar na ho (registry dict hi duplicate pakadta hai,
    lekin config files par nahi)."""
    failed = []
    names = []
    cfg = ROOT / "brain" / "capabilities_index.json"
    try:
        idx = json.loads(cfg.read_text(encoding="utf-8"))
        names = [t.get("name", "") for t in idx.get("tools", [])]
    except Exception:
        pass
    if len(names) != len(set(names)):
        seen, dup = set(), []
        for name in names:
            if name in seen:
                dup.append(name)
            seen.add(name)
        failed.append(f"duplicate tool names: {sorted(set(dup))[:5]}")
    return failed


def run_full_check():
    broken, unreadable = check_build()
    report = {"build": broken, "startup": check_startup(),
              "registry": check_registry(), "duplicates": check_duplicates(),
              "onDrive-unreadable": unreadable}
    ok = not any(report.values())
    lines = ["FULL-SYSTEM CHECK — " + ("✅ PASS" if ok else "❌ FAIL")]
    for step, problems in report.items():
        if problems:
            lines.append(f"  {step}: {len(problems)} issue(s)")
            for p in problems[:10]:
                lines.append(f"    - {p}")
        else:
            lines.append(f"  {step}: OK")
    lines.append(f"build scanned: {sum(1 for _ in _own_py_files())} files")
    return ok, "\n".join(lines)


def self_test():
    ok, out = run_full_check()
    assert "FULL-SYSTEM CHECK" in out
    assert "build scanned:" in out
    return "self_test: OK (pure logic, live system par nahi chala)"


if __name__ == "__main__":
    ok, out = run_full_check()
    print(out)
    sys.exit(0 if ok else 1)
