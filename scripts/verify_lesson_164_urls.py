# -*- coding: utf-8 -*-
"""Verify the five remaining repos of Hassan's 164-list against GitHub.

For every slug it records, as evidence (never a guess):
  * whether the repo exists and is public (HTTP status, redirect -> final name)
  * the licence GitHub reports (spdx_id + name), read from the API
  * stars / language / default branch / size (KB) / archived flag
  * last push date

Output: brain/data/empire_batch_164_audit.json  (one row per slug, with the
UTC timestamp of the check).

Usage:
    python scripts/verify_lesson_164_urls.py
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "brain" / "data" / "empire_batch_164_audit.json"
SLUGS = [
    "tavily-ai/tavily-python",
    "jsvine/pdfplumber",
    "eliasdabbas/advertools",
    "declare-lab/MELD",
    "asgeirtj/system_prompts_leaks",
]


def get(url: str) -> tuple[int, dict]:
    req = urllib.request.Request(url, headers={
        "User-Agent": "OKTIMAS-audit/1.0",
        "Accept": "application/vnd.github+json",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        try:
            body = json.loads(exc.read().decode("utf-8", "replace"))
        except Exception:
            body = {"error": str(exc)}
        return exc.code, body
    except Exception as exc:  # noqa: BLE001 - network flake must be recorded
        return 0, {"error": "%s: %s" % (type(exc).__name__, exc)}


def main() -> int:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = []
    for slug in SLUGS:
        code, meta = get("https://api.github.com/repos/" + slug)
        lic_code, lic_meta = (0, {}) if code != 200 else get(
            "https://api.github.com/repos/%s/license" % slug)
        lic = (lic_meta.get("license") or {}) if isinstance(lic_meta, dict) else {}
        row = {
            "slug": slug,
            "checked_utc": now,
            "status": code,
            "ok": code == 200,
            "full_name": meta.get("full_name", ""),
            "html_url": meta.get("html_url", ""),
            "description": (meta.get("description") or "")[:300],
            "license_spdx": lic.get("spdx_id") or ("NONE" if code == 200 else ""),
            "license_name": lic.get("name") or "",
            "license_status": lic_code,
            "stars": meta.get("stargazers_count"),
            "language": meta.get("language"),
            "size_kb": meta.get("size"),
            "archived": meta.get("archived"),
            "default_branch": meta.get("default_branch"),
            "pushed_at": meta.get("pushed_at"),
            "error": "" if code == 200 else str(meta.get("message") or meta.get("error") or "")[:200],
        }
        rows.append(row)
        print("%-38s http=%s licence=%s stars=%s size=%sKB%s" % (
            slug, code, row["license_spdx"] or "-", row["stars"], row["size_kb"],
            ("  ERROR: " + row["error"]) if row["error"] else ""))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"generated_utc": now, "rows": rows}, indent=1,
                              ensure_ascii=False), encoding="utf-8")
    print("\nwritten -> %s" % OUT.relative_to(ROOT))
    return 0 if all(r["ok"] for r in rows) else 2


if __name__ == "__main__":
    sys.exit(main())
