#!/usr/bin/env python3
"""Third alias pass for batch 650gk: try the slug minus its invented suffix.

The list appends words that are not part of the real repository name
(`redis/stack-hub`, `GoogleCloudPlatform/dialogflow-cx-samples`,
`tauri-apps/bundler-hub`).  When the owner catalog has too many repos to page
through, the honest cheap test is: does `owner/<name without the suffix>` exist?

Acceptance: the variant must answer 200 on api.github.com; the first hit wins and
is recorded with `how="variant"`.  Rows that still fail stay `none`.

Run: python scripts/lesson_650gk_slug_variants.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
BATCH = "650gk"
API = "https://api.github.com"

SUFFIXES = ("-hub", "-demo", "-demos", "-examples", "-samples", "-templates",
            "-docs", "-plugins", "-plugin", "-sdk", "-starter", "-starters",
            "-kit", "-tools", "-tool", "-app", "-apps", "-official", "-guide",
            "-cookbook", "-recipes", "-notebooks", "-collections")


def token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("GITHUB_TOKEN", "").strip()


TOKEN = token()
HEADERS = {"Accept": "application/vnd.github+json", "User-Agent": "oktimas-repo-sync",
           **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})}


def exists(slug: str) -> str:
    req = urllib.request.Request(f"{API}/repos/{slug}", headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.load(resp)
            return str(data.get("full_name") or "")
    except urllib.error.HTTPError:
        return ""
    except Exception:  # noqa: BLE001
        return ""


def variants(listed: str) -> list[str]:
    owner, _, name = listed.partition("/")
    out: list[str] = []
    for suf in SUFFIXES:
        if name.lower().endswith(suf) and len(name) > len(suf) + 2:
            out.append(f"{owner}/{name[: -len(suf)]}")
    # also `name-samples` -> `name` for "shared-samples" style, and `-hub` inside
    if "-hub-" in name:
        out.append(f"{owner}/{name.replace('-hub-', '-')}")
    seen, uniq = set(), []
    for v in out:
        if v.lower() not in seen and v.lower() != listed.lower():
            seen.add(v.lower())
            uniq.append(v)
    return uniq


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    alias_file = DATA / f"empire_batch_{BATCH}_aliases.json"
    payload = json.loads(alias_file.read_text(encoding="utf-8"))
    rows = payload["rows"]
    todo = [k for k, v in rows.items() if v.get("how") == "none" and "/" in str(v.get("listed", ""))]
    print(f"rows to test: {len(todo)}")

    found = 0
    for k in todo:
        listed = rows[k]["listed"]
        for cand in variants(listed):
            real = exists(cand)
            if real:
                rows[k] = {"slug": real, "how": "variant", "listed": listed,
                           "evidence": f"slug variant of the listed name: {cand}"}
                found += 1
                break
    counts: dict[str, int] = {}
    for v in rows.values():
        counts[v["how"]] = counts.get(v["how"], 0) + 1
    print(f"variant-resolved: {found} | counts {counts}")

    if args.dry_run:
        return 0

    payload["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload["counts"] = counts
    alias_file.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    spec = json.loads((DATA / "empire_specs.json").read_text(encoding="utf-8"))
    known = {str(r.get("slug", "")).lower() for r in spec if isinstance(r, dict)}
    resolved = {k: v for k, v in rows.items() if v["slug"]}
    st = json.loads((DATA / f"empire_batch_{BATCH}_status.json").read_text(encoding="utf-8"))
    st.update({
        "generated_at": payload["generated_at"],
        "resolved": len(resolved),
        "already_in_manifest": sum(1 for v in resolved.values() if v["slug"].lower() in known),
        "new_rows": sum(1 for v in resolved.values() if v["slug"].lower() not in known),
        "unique_repos": len({v["slug"].lower() for v in resolved.values()}),
        "unresolved": len(rows) - len(resolved),
        "by_how": counts,
    })
    (DATA / f"empire_batch_{BATCH}_status.json").write_text(
        json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"status: {st}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
