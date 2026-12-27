"""Fast evidence for the dead-code quarantine candidates (no registry import).

For each module: file facts, git-grep references (one call per stem, fast),
registry mention in tool_registry.py, safe_import naming-convention risk, tests.

Outputs C:\\OKTIMAS_AUDIT\\quarantine_triage.json and prints a verdict table.

Run: python scripts/triage_quarantine_fast.py
"""
from __future__ import annotations

import ast
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = Path(r"C:\OKTIMAS_AUDIT\dead_code.json")
OUT = Path(r"C:\OKTIMAS_AUDIT\quarantine_triage.json")


def git(*args: str, timeout: int = 120) -> str:
    try:
        p = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True,
                           text=True, timeout=timeout)
        return p.stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def doc_and_defs(path: Path) -> tuple[str, list[str]]:
    try:
        src = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return "", []
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return "<syntax error>", []
    doc = (ast.get_docstring(tree) or "").strip().splitlines()[0][:160] if ast.get_docstring(tree) else ""
    defs = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    return doc, defs


def grep_files(pattern: str, paths: list[str]) -> list[str]:
    out = git("grep", "-l", "-E", pattern, "--", *paths)
    return [ln.strip() for ln in out.splitlines() if ln.strip()]


def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    mods = audit.get("quarantine_modules", [])
    reg_text = (ROOT / "brain" / "tool_registry.py").read_text(encoding="utf-8", errors="ignore")
    safe_text = (ROOT / "brain" / "safe_import.py").read_text(encoding="utf-8", errors="ignore")

    rows = []
    for mod in mods:
        stem = mod.split(".")[-1]
        path = ROOT / (mod.replace(".", "/") + ".py")
        row = {"module": mod, "stem": stem, "file": str(path), "exists": path.exists()}
        if path.exists():
            row["size_kb"] = round(path.stat().st_size / 1024, 1)
            row["lines"] = len(path.read_text(encoding="utf-8", errors="ignore").splitlines())
            doc, defs = doc_and_defs(path)
            row["doc"] = doc
            row["defs"] = defs[:14]
            row["age_hours"] = round((time.time() - path.stat().st_mtime) / 3600, 1)
            row["git_status"] = git("status", "--porcelain", "--", str(path.relative_to(ROOT))) or "clean"
        hits = grep_files(stem, ["brain", "tools", "scripts", "tests", "api"])
        hits = [h for h in hits if h != str(path.relative_to(ROOT))]
        row["refs"] = hits[:12]
        row["ref_count"] = len(hits)
        row["in_tool_registry"] = stem in reg_text
        # safe_import convention: tool name <name> maps to brain.<name>_integration
        base = stem[:-len("_integration")] if stem.endswith("_integration") else stem
        row["safe_import_stem"] = base
        row["safe_import_mentioned"] = base in safe_text
        row["test_file"] = next((str(p.relative_to(ROOT)) for p in [
            ROOT / "tests" / f"test_{stem}.py",
            ROOT / "tests" / f"test_{base}.py",
            ROOT / "tests" / f"test_{base}_layer.py",
        ] if p.exists()), "")
        rows.append(row)

    OUT.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    for r in rows:
        print(f"\n{r['module']}")
        print(f"  {r.get('size_kb', 0)} KB / {r.get('lines', 0)} lines | git: {r.get('git_status', '')[:60]} | age {r.get('age_hours', '?')}h")
        print(f"  doc    : {r.get('doc', '')[:130]}")
        print(f"  defs   : {', '.join(r.get('defs', []))[:200]}")
        print(f"  refs   : {r['ref_count']} {r['refs'][:6]}")
        print(f"  registry mention: {r['in_tool_registry']} | safe_import stem '{r['safe_import_stem']}' mentioned: {r['safe_import_mentioned']}")
        print(f"  tests  : {r['test_file'] or '-'}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
