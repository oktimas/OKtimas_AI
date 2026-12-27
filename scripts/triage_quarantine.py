"""Evidence for each dead-code quarantine candidate — decide keep/fix/archive.

For every module in the fresh audit's `quarantine_modules`:
  * file exists? size, lines, first docstring line, top-level defs
  * is it registered in brain.tool_registry? (a registry entry = LIVE, never delete)
  * is its stem referenced anywhere in brain/, tools/, scripts/, tests/?
  * is it imported anywhere (literal)?
  * is there a test file for it?
  * git tracked/modified/age

Prints one verdict per module and writes JSON to C:\\OKTIMAS_AUDIT\\quarantine_triage.json.

Run: python scripts/triage_quarantine.py
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
AUDIT = Path(r"C:\OKTIMAS_AUDIT\dead_code.json")
OUT = Path(r"C:\OKTIMAS_AUDIT\quarantine_triage.json")


def git(args: list[str]) -> str:
    try:
        p = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True,
                           text=True, timeout=60)
        return p.stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def module_path(mod: str) -> Path:
    return ROOT / (mod.replace(".", "/") + ".py")


def doc_and_defs(path: Path) -> tuple[str, list[str]]:
    try:
        src = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return "", []
    doc = ""
    defs = []
    try:
        tree = ast.parse(src)
        doc = (ast.get_docstring(tree) or "").strip().splitlines()[0][:140] if ast.get_docstring(tree) else ""
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                defs.append(node.name)
            elif isinstance(node, ast.ClassDef):
                defs.append(node.name)
    except SyntaxError:
        defs = ["<syntax error>"]
    return doc, defs


def references(stem: str, own: Path) -> list[str]:
    """Files (not this module) that literally mention the stem."""
    hits = []
    for base in ("brain", "tools", "scripts", "tests", "api"):
        d = ROOT / base
        if not d.exists():
            continue
        for p in d.rglob("*.py"):
            if p == own:
                continue
            try:
                t = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if stem in t:
                hits.append(str(p.relative_to(ROOT)))
    return hits


def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    mods = audit.get("quarantine_modules", [])
    from brain import tool_registry as tr
    tools = tr.TOOLS

    rows = []
    for mod in mods:
        path = module_path(mod)
        stem = mod.split(".")[-1]
        row = {"module": mod, "file": str(path) if path.exists() else "",
               "exists": path.exists()}
        if path.exists():
            row["size_kb"] = round(path.stat().st_size / 1024, 1)
            row["lines"] = len(path.read_text(encoding="utf-8", errors="ignore").splitlines())
            doc, defs = doc_and_defs(path)
            row["doc"] = doc
            row["defs"] = defs[:12]
            row["age_hours"] = round((time.time() - path.stat().st_mtime) / 3600, 1)
            row["git_status"] = git(["status", "--porcelain", "--", str(path.relative_to(ROOT))]) or "clean/tracked"
            # registry: any tool whose func lives in this module or name matches stem
            reg = []
            for name, spec in tools.items():
                fn = spec.get("func")
                fmod = getattr(fn, "_module", None) or getattr(fn, "__module__", "")
                if fmod == mod or name == stem or name.endswith("_" + stem):
                    reg.append(name)
            row["registry_tools"] = reg[:10]
            row["registry_count"] = len(reg)
            row["refs"] = references(stem, path)[:10]
            row["ref_count"] = len(references(stem, path))
            tf = ROOT / "tests" / ("test_" + stem + ".py")
            row["test_file"] = str(tf.relative_to(ROOT)) if tf.exists() else ""
            row["mentions_in_tests"] = git(["grep", "-l", stem, "--", "tests"])[:300]
        rows.append(row)

    OUT.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    for r in rows:
        print(f"\n{r['module']}")
        print(f"  file      : {r.get('file', '?')} ({r.get('size_kb', 0)} KB, {r.get('lines', 0)} lines)")
        print(f"  doc       : {r.get('doc', '')[:110]}")
        print(f"  defs      : {', '.join(r.get('defs', []))[:240]}")
        print(f"  registry  : {r.get('registry_count', 0)} tools {r.get('registry_tools', [])[:5]}")
        print(f"  refs      : {r.get('ref_count', 0)} {r.get('refs', [])[:5]}")
        print(f"  tests     : {r.get('test_file') or '-'} | mentions: {r.get('mentions_in_tests', '')[:120]}")
        print(f"  git       : {r.get('git_status', '')[:80]} | age_h {r.get('age_hours', '?')}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
