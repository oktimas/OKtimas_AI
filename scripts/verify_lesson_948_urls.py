"""Verify the 948-list slugs GitHub could not find — evidence, never guessing.

For every row whose licence lookup returned NOT-FOUND, ask the GitHub *search*
API for repositories with that name and print the best candidates:

    number | claimed slug | candidate full_name (stars, language)

The result is a review sheet; the list file is only edited after a candidate is
confirmed 200-OK by the resolver (`--force`).

    python scripts/verify_lesson_948_urls.py
    python scripts/verify_lesson_948_urls.py --json out.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_948 as ub  # noqa: E402

LIC = ROOT / "brain" / "data" / "empire_lesson_948_licenses.json"


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
UA = {"User-Agent": "oktimas-url-verifier", "Accept": "application/vnd.github+json"}
if TOKEN:
    UA["Authorization"] = "Bearer " + TOKEN


def search(name: str, owner: str) -> list:
    query = "%s in:name" % name
    if owner:
        query += " user:%s" % owner
    url = "https://api.github.com/search/repositories?q=" + urllib.parse.quote(query) + "&per_page=5"
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return [{"error": "HTTP %d" % exc.code}]
    except Exception as exc:  # noqa: BLE001
        return [{"error": str(exc)}]
    out = []
    for item in (data.get("items") or [])[:5]:
        out.append({"full_name": item.get("full_name"),
                    "stars": item.get("stargazers_count"),
                    "language": item.get("language"),
                    "archived": item.get("archived")})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args()
    bad = []
    try:
        rows = json.loads(LIC.read_text(encoding="utf-8"))
        bad = [r for r in rows if r.get("license") in ("NOT-FOUND", "RATE-LIMITED")]
    except Exception:
        pass
    if not bad:
        print("nothing to verify — licence file has no NOT-FOUND rows")
        return 0
    sheet = []
    for row in sorted(bad, key=lambda r: r.get("num", 0)):
        slug = str(row.get("slug", ""))
        owner, _, name = slug.partition("/")
        cands = search(name, owner)
        if not cands or cands[0].get("error"):
            cands = search(name, "")
        sheet.append({"num": row.get("num"), "slug": slug, "candidates": cands})
        line = "%3s | %-42s | %s" % (
            row.get("num"), slug,
            ", ".join("%s(%s)" % (c.get("full_name"), c.get("stars"))
                      for c in cands[:3] if c.get("full_name")) or "no match")
        print(line, flush=True)
        time.sleep(1.6)
    if args.json:
        Path(args.json).write_text(json.dumps(sheet, indent=1, ensure_ascii=False), encoding="utf-8")
        print("wrote %s" % args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
