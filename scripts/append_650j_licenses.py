#!/usr/bin/env python3
"""Append the batch-650j licence ledger — every row, evidence kept separate.

Two columns of truth are never mixed:

    API licence        -> GitHub `license.spdx_id`   (metadata, may be NOASSERTION)
    file licence       -> read from the clone's own LICENSE/COPYING file
    verified           -> True only when a real file was read

Appended, never rewritten: existing sections of `repo_sync/LICENSE_LEDGER.md`
stay exactly as they are (a backup is taken before the append).

Run: python scripts/append_650j_licenses.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650j as ub  # noqa: E402

DATA = ROOT / "brain" / "data"
LEDGER = ROOT / "repo_sync" / "LICENSE_LEDGER.md"
VERIFY = ROOT / "repo_sync" / "state" / "verify_650j.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    checks = json.loads((DATA / "empire_batch_650j_url_check.json").read_text(encoding="utf-8"))["rows"]
    aliases = json.loads((DATA / "empire_batch_650j_aliases.json").read_text(encoding="utf-8"))["aliases"]
    verify = json.loads(VERIFY.read_text(encoding="utf-8"))["repos"] if VERIFY.exists() else {}

    seen, rows = set(), []
    for r in ub.repo_rows():
        key = r["slug"].lower()
        if key in seen:
            continue
        seen.add(key)
        num = str(r["num"])
        api_lic = (checks.get(num) or {}).get("license") or (aliases.get(num) or {}).get("license") or ""
        v = verify.get(r["slug"], {})
        rows.append({
            "slug": r["slug"], "num": r["num"],
            "listed_as": (aliases.get(num) or {}).get("listed_as", ""),
            "approx": bool((aliases.get(num) or {}).get("approximation")),
            "api_license": api_lic or "NOASSERTION",
            "file": v.get("license_file", ""),
            "first_line": (v.get("license_first_line", "") or "").replace("|", "/"),
            "head": v.get("head_sha", ""),
            "cloned": v.get("status") == "ok",
        })

    verified = sum(1 for r in rows if r["file"])
    api_only = len(rows) - verified
    lines = [
        "",
        "---",
        "",
        f"## Batch 650J — Hassan's twelfth list ({len(rows)} unique repos, 2026-12-16)",
        "",
        "Appended by `scripts/append_650j_licenses.py`. Nothing above this line was "
        "edited. `licence file` means a real `LICENSE`/`COPYING` file was read inside "
        "the clone; an empty value means only API metadata exists and the row must "
        "stay `license_verified: false` in the manifest.",
        "",
        f"- unique repos: **{len(rows)}**",
        f"- licence read from a real file: **{verified}**",
        f"- API metadata only (not verified): **{api_only}**",
        f"- approximated upstream (flagged): **{sum(1 for r in rows if r['approx'])}**",
        "",
        "| # | slug | listed as | API licence | licence file | first line | HEAD |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in sorted(rows, key=lambda x: x["num"]):
        lines.append(
            f"| {r['num']} | `{r['slug']}` | "
            f"{('`' + r['listed_as'] + '`') if r['listed_as'] else ''} | "
            f"{r['api_license']} | {('yes' if r['file'] else '—')} | "
            f"{r['first_line'][:70]} | `{r['head'][:10]}` |")
    lines.append("")

    print(f"rows {len(rows)} | file-verified {verified} | api-only {api_only}")
    if args.dry_run:
        print("dry-run: nothing written")
        return 0

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = LEDGER.with_suffix(f".md.{stamp}.bak")
    shutil.copy2(LEDGER, bak)
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"appended to {LEDGER.relative_to(ROOT)} (backup {bak.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
