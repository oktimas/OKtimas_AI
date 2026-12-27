"""Find real GitHub candidates for the 650-list rows GitHub answered 404 to.

Evidence only, never guessing: for every row whose verification returned a
non-200 status, ask the GitHub *search* API for repositories with that name and
record the best candidates (full_name, stars, language).  Nothing is written to
the list file here — `scripts/fix_lesson_650_urls.py` applies only candidates
that a second `GET /repos/{slug}` confirms.

    python scripts/verify_lesson_650_urls.py
    python scripts/verify_lesson_650_urls.py --json brain/data/empire_lesson_650_url_candidates.json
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

from brain import user_batch_650 as ub  # noqa: E402

GH = ROOT / "brain" / "data" / "empire_lesson_650_github.json"


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-url-verifier", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def search(query: str) -> list:
    url = ("https://api.github.com/search/repositories?q="
           + urllib.parse.quote(query) + "&per_page=8&sort=stars")
    req = urllib.request.Request(url, headers=HEAD)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return [{"error": "HTTP %d" % exc.code}]
    except Exception as exc:  # noqa: BLE001
        return [{"error": str(exc)}]
    out = []
    for item in (data.get("items") or [])[:8]:
        out.append({
            "full_name": item.get("full_name"),
            "stars": item.get("stargazers_count"),
            "language": item.get("language"),
            "archived": item.get("archived"),
            "description": (item.get("description") or "")[:120],
        })
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(ROOT / "brain" / "data" /
                                          "empire_lesson_650_url_candidates.json"))
    ap.add_argument("--only-flagged", action="store_true",
                    help="only rows the user flagged with 'check karo'")
    args = ap.parse_args()

    try:
        gh = {str(k).lower(): v for k, v in
              json.loads(GH.read_text(encoding="utf-8")).items()}
    except Exception:
        gh = {}
    bad = [r for r in ub.repo_rows()
           if gh.get(r["slug_lower"], {}).get("status") != 200
           and (not args.only_flagged or r["flag"] == "q")]
    print("%d rows need a URL check" % len(bad), flush=True)

    sheet = []
    for row in bad:
        owner, _, name = row["slug"].partition("/")
        cands = [c for c in search("%s in:name" % name) if c.get("full_name")]
        if not any(str(c["full_name"]).lower().endswith("/" + name.lower()) for c in cands):
            extra = [c for c in search("%s in:name" % row["name"]) if c.get("full_name")]
            seen = {c["full_name"] for c in cands}
            cands += [c for c in extra if c["full_name"] not in seen]
        sheet.append({"num": row["num"], "slug": row["slug"], "flag": row["flag"],
                      "candidates": cands[:6]})
        best = ", ".join("%s(%s)" % (c["full_name"], c.get("stars")) for c in cands[:3])
        print("%3d | %-44s | %s" % (row["num"], row["slug"], best or "no match"), flush=True)
        time.sleep(1.4)

    Path(args.json).write_text(json.dumps(sheet, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote %s (%d rows)" % (args.json, len(sheet)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
