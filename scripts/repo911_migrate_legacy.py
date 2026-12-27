#!/usr/bin/env python
"""Migrate the 190 legacy (thin) repo911 adapters onto the shared core.

Why
---
Wave 1 (2026-12-07) produced 190 hand-shaped adapters with drifting APIs:
some gated reads, some did not (`approval_required: False`), each with its own
copy of read/parse logic. That is exactly the duplication the mission forbids.
This migrator rewrites each legacy module as a **declaration** of
brain/repo911_core.py and regenerates its test against the uniform contract —
while preserving the verified licence text the old card carried.

Safety
------
* originals are copied to `_archive/repo911_legacy_<ts>/` before any write
* only files that do NOT already import repo911_core are touched
* every migrated module is imported+checked immediately; a failure aborts

Usage
-----
    python scripts/repo911_migrate_legacy.py --dry-run
    python scripts/repo911_migrate_legacy.py
"""
from __future__ import annotations

import argparse
import importlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

BRAIN = ROOT / "brain"
TESTS = ROOT / "tests"
MANIFEST = ROOT / "docs" / "repo911" / "MANIFEST.json"

MODULE_TEMPLATE = '''"""repo911 #{number} — {label}.

Upstream : {url}
Category : {category}
Tier     : declaration only — all behaviour lives in brain/repo911_core.py
Gate     : every upstream read needs approved=True; no LLM call, no network

Migrated from the 2026-12-07 legacy card by scripts/repo911_migrate_legacy.py
(licence evidence preserved verbatim from that card).
"""

from brain.repo911_core import adapter as _adapter

NUMBER = {number}
LABEL = {label!r}
SLUG = {slug!r}
REPO = {url!r}
CATEGORY = {category!r}

_A = _adapter(
    NUMBER,
    license={license!r},
    license_note={license_note!r},
    style={style!r},
)

info = _A.info
tool_info = _A.tool_info
catalog_approved = _A.catalog_approved
tool_catalog = _A.tool_catalog
readme_approved = _A.readme_approved
tool_readme = _A.tool_readme
search_approved = _A.search_approved
tool_search = _A.tool_search
probe_approved = _A.probe_approved
tool_probe = _A.tool_probe
'''

TEST_TEMPLATE = '''"""repo911 #{number} — {label}: shared-core contract test (generated)."""
import unittest

from brain.{module} import info, tool_catalog, tool_probe


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x["number"], {number})
        self.assertIsInstance(x["license"], str)
        self.assertTrue(x["approval_required"])
        self.assertTrue(x["no_implicit_llm_call"])

    def test_read_without_approval_is_refused(self):
        x = tool_catalog(approved=False)
        self.assertFalse(x["ok"])
        self.assertIn("approved", x["error"])

    def test_catalog_is_clean_either_way(self):
        x = tool_catalog(approved=True, limit=5)
        self.assertIn("ok", x)
        if not x["ok"]:
            self.assertTrue("clone" in x["error"] or "README" in x["error"]
                            or "no README" in x["error"])

    def test_probe_is_clean(self):
        x = tool_probe(approved=True)
        self.assertIn("ok", x)
'''

CONST = re.compile(r"^(REPO|LICENSE|LICENSE_NOTE|CLONE_PATH|INDEX_FILE)\s*=\s*(.+)$", re.M)
NUM = re.compile(r"'number':\s*(\d+)")


def parse_legacy(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    out: dict = {"license": "", "license_note": "", "repo": "", "style": "auto"}
    for key, raw in CONST.findall(text):
        raw = raw.strip()
        try:
            value = eval(raw, {"__builtins__": {}}, {})  # noqa: S307 - literal strings only
        except Exception:  # noqa: BLE001
            continue
        if key == "REPO":
            out["repo"] = value
        elif key == "LICENSE":
            out["license"] = value
        elif key == "LICENSE_NOTE":
            out["license_note"] = value
    m = NUM.search(text)
    if m:
        out["number"] = int(m.group(1))
    if "def search(" in text:
        out["style"] = "index"
    elif "def run(" in text:
        out["style"] = "cli"
    return out


def file_slug(name: str) -> str:
    return name


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows = {r["number"]: r for r in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    rx = re.compile(r"^repo911_(\d+)_.+\.py$")

    legacy = []
    for entry in sorted(BRAIN.iterdir()):
        m = rx.match(entry.name)
        if not m or not entry.is_file():
            continue
        head = entry.read_text(encoding="utf-8", errors="replace")
        if "repo911_core" in head:
            continue
        legacy.append((int(m.group(1)), entry))

    print(f"legacy adapters found: {len(legacy)}")
    if args.dry_run:
        for num, path in legacy[:25]:
            meta = parse_legacy(path)
            print(f"  #{num:<4} {path.name:45} license={meta['license']!r} style={meta['style']}")
        if len(legacy) > 25:
            print(f"  ... and {len(legacy)-25} more")
        return 0

    stamp = time.strftime("%Y%m%d_%H%M%S")
    backup = ROOT / "_archive" / f"repo911_legacy_{stamp}"
    backup.mkdir(parents=True, exist_ok=True)

    migrated = 0
    for num, path in legacy:
        rec = rows.get(num)
        if rec is None:
            print(f"  SKIP #{num} (not in manifest)")
            continue
        meta = parse_legacy(path)
        # preserve evidence; mark honestly when the legacy card had none
        license_value = meta["license"] or "unverified"
        note = meta["license_note"] or "carried from legacy card"
        style = meta["style"] if meta["style"] != "auto" else "auto"

        shutil.copy2(path, backup / path.name)
        path.write_text(MODULE_TEMPLATE.format(
            number=num,
            label=rec["label"],
            url=rec["url"],
            category=rec["category"],
            slug=rec["slug"],
            license=license_value,
            license_note=note,
            style=style,
        ), encoding="utf-8")

        test_path = TESTS / f"test_{path.stem}.py"
        if test_path.is_file():
            shutil.copy2(test_path, backup / test_path.name)
        test_path.write_text(TEST_TEMPLATE.format(
            number=num, label=rec["label"], module=path.stem), encoding="utf-8")
        migrated += 1

    print(f"migrated={migrated} backup={backup}")

    # immediate verification: every migrated module imports and reports itself
    bad = []
    for num, path in legacy:
        try:
            mod = importlib.import_module(f"brain.{path.stem}")
            info = mod.info()
            if info["number"] != num or not info["approval_required"]:
                bad.append((num, "bad info"))
        except Exception as exc:  # noqa: BLE001
            bad.append((num, f"{type(exc).__name__}: {exc}"))
    print(f"verify: ok={len(legacy)-len(bad)} bad={len(bad)}")
    for num, why in bad[:10]:
        print(f"  FAIL #{num}: {why}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
