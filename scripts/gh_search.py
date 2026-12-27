"""Search GitHub for a repo name and print candidates — a review helper.

Used while repairing the 650 list: confirms nothing, only reports what the
GitHub search API returns for a query (with owner filter).

    python scripts/gh_search.py "brewblox in:name"
    python scripts/gh_search.py "purpleair in:name"
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _token() -> str:
    try:
        for line in (ROOT / ".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


TOKEN = _token()
HEAD = {"User-Agent": "oktimas-search", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEAD["Authorization"] = "Bearer " + TOKEN


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: gh_search.py <query> [<query> ...]")
        return 2
    for query in sys.argv[1:]:
        url = ("https://api.github.com/search/repositories?q="
               + urllib.parse.quote(query) + "&per_page=6&sort=stars")
        req = urllib.request.Request(url, headers=HEAD)
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as exc:
            print("%-40s HTTP %d" % (query, exc.code))
            continue
        except Exception as exc:  # noqa: BLE001
            print("%-40s %s" % (query, exc))
            continue
        print("QUERY %s" % query)
        for item in (data.get("items") or [])[:6]:
            print("   %-46s %6s %-12s %s" % (
                item.get("full_name"), item.get("stargazers_count"),
                item.get("language"), (item.get("description") or "")[:70]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
