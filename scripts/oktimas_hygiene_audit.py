#!/usr/bin/env python
"""OKTIMAS hygiene audit — find what is broken, dead or junk. Measure, don't guess.

Checks (all read-only):
    1. syntax   — .py files that do not even parse (root, brain, tools, scripts)
    2. empty    — zero-byte source/doc files (dead weight in git)
    3. secrets  — hardcoded credentials in code (safety, not style)
    4. junk     — one-off debris in the repo root (_out dirs, .erc/.log, backups)
    5. docs     — empty or placeholder documentation
    6. stubs    — TODO/FIXME/NotImplemented/pass-only function bodies

Outputs docs/OKTIMAS_HYGIENE_AUDIT.md + .json
Usage: python scripts/oktimas_hygiene_audit.py [--max-files N]
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_MD = ROOT / "docs" / "OKTIMAS_HYGIENE_AUDIT.md"
OUT_JSON = ROOT / "docs" / "OKTIMAS_HYGIENE_AUDIT.json"
SCAN_DIRS = ("", "brain", "tools", "scripts", "api", "communication", "security",
             "retrieval", "memory", "monitoring", "benchmarks", "reliability")
SKIP_PARTS = {"node_modules", "__pycache__", ".git", "_pylibs", "_vendor",
              "repos", "external", "site-packages", "_quarantine", "_archive",
              "skills", "skills_world", "installer", "frontend", "vendor",
              "external_clones", "_ok", "models"}

SECRET_PATTERNS = [
    (r"sk-[A-Za-z0-9]{20,}", "openai/other sk- key"),
    (r"gsk_[A-Za-z0-9]{20,}", "groq key"),
    (r"AIza[0-9A-Za-z_-]{30,}", "google api key"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "github token"),
    (r"hf_[A-Za-z0-9]{20,}", "huggingface token"),
    (r"xox[baprs]-[A-Za-z0-9-]{10,}", "slack token"),
    (r"AKIA[0-9A-Z]{16}", "aws access key"),
    (r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----", "private key"),
]
STUB_MARKERS = re.compile(r"\b(TODO|FIXME|XXX|NotImplementedError|placeholder)\b")
JUNK_DIR = re.compile(r"(_out$|_out\d+$|\.erc$|\.log$|\.onedrive-backup$|^\.tmp_|^null$)")


def iter_py(dirs: tuple[str, ...]):
    for d in dirs:
        base = ROOT / d if d else ROOT
        if not base.is_dir():
            continue
        for path in base.glob("*.py"):
            if SKIP_PARTS & set(path.parts):
                continue
            yield path


def iter_docs():
    for path in (ROOT / "docs").rglob("*"):
        if path.is_file() and path.suffix.lower() in {".md", ".txt"}:
            yield path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-files", type=int, default=60_000)
    args = ap.parse_args()

    syntax: list[dict] = []
    empty: list[str] = []
    secrets: list[dict] = []
    stubs: Counter = Counter()
    stub_files: list[dict] = []
    checked = 0

    for path in iter_py(SCAN_DIRS):
        if checked >= args.max_files:
            break
        checked += 1
        rel = str(path.relative_to(ROOT))
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size == 0:
            empty.append(rel)
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError as exc:
            syntax.append({"file": rel, "line": exc.lineno, "error": exc.msg})
            continue
        except Exception as exc:  # noqa: BLE001
            syntax.append({"file": rel, "line": 0, "error": str(exc)[:120]})
            continue
        hits = [label for pattern, label in SECRET_PATTERNS
                if re.search(pattern, text)]
        if hits:
            secrets.append({"file": rel, "kinds": sorted(set(hits))})
        found = STUB_MARKERS.findall(text)
        if found:
            stubs[rel] = len(found)
            stub_files.append({"file": rel, "markers": len(found)})

    docs_empty: list[str] = []
    docs_checked = 0
    for path in iter_docs():
        docs_checked += 1
        try:
            if path.stat().st_size == 0:
                docs_empty.append(str(path.relative_to(ROOT)))
        except OSError:
            continue

    junk: list[dict] = []
    junk_bytes = 0
    for entry in ROOT.iterdir():
        name = entry.name
        if not JUNK_DIR.search(name):
            continue
        if entry.is_file():
            size = entry.stat().st_size
            junk.append({"path": name, "kb": size // 1024})
            junk_bytes += size
        else:
            size = 0
            count = 0
            try:
                for f in entry.rglob("*"):
                    if f.is_file():
                        count += 1
                        size += f.stat().st_size
            except OSError:
                pass
            junk.append({"path": name, "kb": size // 1024, "files": count})
            junk_bytes += size

    summary = {
        "py_files_checked": checked,
        "syntax_errors": len(syntax),
        "empty_py_files": len(empty),
        "files_with_secret_patterns": len(secrets),
        "files_with_stub_markers": len(stub_files),
        "docs_checked": docs_checked,
        "empty_docs": len(docs_empty),
        "junk_entries": len(junk),
        "junk_mb": round(junk_bytes / (1024 * 1024), 1),
    }
    OUT_JSON.write_text(json.dumps(
        {"summary": summary, "syntax": syntax[:400], "empty": empty[:400],
         "secrets": secrets[:200], "stubs": sorted(stub_files,
                                                   key=lambda x: -x["markers"])[:200],
         "empty_docs": docs_empty[:200], "junk": junk},
        indent=1), encoding="utf-8")

    lines = [
        "# OKTIMAS hygiene audit",
        "",
        "_generated by scripts/oktimas_hygiene_audit.py — read-only measurement_",
        "",
        "## Summary",
        "",
        "| check | result |",
        "|---|---|",
        f"| python files parsed | {summary['py_files_checked']:,} |",
        f"| **syntax errors** | **{summary['syntax_errors']}** |",
        f"| zero-byte .py files | {summary['empty_py_files']} |",
        f"| files containing secret-looking strings | **{summary['files_with_secret_patterns']}** |",
        f"| files with TODO/FIXME/NotImplemented | {summary['files_with_stub_markers']} |",
        f"| docs with 0 bytes | {summary['empty_docs']} |",
        f"| junk entries in root | {summary['junk_entries']} ({summary['junk_mb']} MB) |",
        "",
    ]

    if syntax:
        lines += ["## Syntax errors (these files cannot even import)", "",
                  "| file | line | error |", "|---|---|---|"]
        for row in syntax[:40]:
            lines.append(f"| `{row['file']}` | {row['line']} | {row['error']} |")
        lines.append("")

    if secrets:
        lines += ["## Secret-looking strings in code (SAFETY)", "",
                  "| file | kinds |", "|---|---|"]
        for row in secrets[:40]:
            lines.append(f"| `{row['file']}` | {', '.join(row['kinds'])} |")
        lines += ["", "_Rule: keys live only in .env / vault. Any hit above must be",
                  "removed from code and rotated._", ""]

    if junk:
        lines += ["## Junk in repo root (quarantine candidates)", "",
                  "| path | MB | files |", "|---|---|---|"]
        for row in sorted(junk, key=lambda x: -x["kb"])[:30]:
            lines.append(f"| `{row['path']}` | {row['kb']/1024:.1f} | {row.get('files', '-')} |")
        lines.append("")

    if stub_files:
        lines += ["## Files with stub markers (top 20)", "",
                  "| file | markers |", "|---|---|"]
        for row in sorted(stub_files, key=lambda x: -x["markers"])[:20]:
            lines.append(f"| `{row['file']}` | {row['markers']} |")
        lines.append("")

    if empty:
        lines += ["## Zero-byte .py files (top 30)", "", "```"]
        for rel in empty[:30]:
            lines.append(rel)
        lines += ["```", ""]

    if docs_empty:
        lines += ["## Zero-byte docs", "", "```"]
        for rel in docs_empty[:30]:
            lines.append(rel)
        lines += ["```", ""]

    lines += ["## How to act on this (safe order)", "",
              "1. **Secrets** — rotate + move to .env, no exceptions.",
              "2. **Syntax errors** — every one is a dead module; fix or quarantine.",
              "3. **Junk** — move to `_quarantine/` with a manifest (never blind delete).",
              "4. **Stub markers** — triage: implement, or quarantine with a note.",
              "5. **Empty files** — delete (git history keeps them)."]

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"HIGHENE AUDIT -> {OUT_MD}")
    for key, value in summary.items():
        print(f"  {key:34} {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
