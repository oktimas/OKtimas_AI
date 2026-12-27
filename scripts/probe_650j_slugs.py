"""Probe a list of GitHub slugs and report the real HTTP answer (no guessing)."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def token() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("GITHUB_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


TOK = token()
SLUGS = [
    "microsoft/onnxscript",
    "paypal/PayPal-Python-SDK",
    "orthanc-server/orthanc",
    "orthanc-team/orthanc",
    "braintrustdata/braintrust-sdk",
    "braintrustdata/braintrust",
    "OpenRouterTeam/openrouter-typescript-sdk",
    "wention/BeautifulSoup4",
    "microsoft/magentic-one",
    "CS-SI/Orekit",
]


def main() -> int:
    print("token:", "yes" if TOK else "NO")
    for slug in SLUGS:
        req = urllib.request.Request(
            "https://api.github.com/repos/" + slug,
            headers={"Accept": "application/vnd.github+json",
                     "User-Agent": "oktimas-repo-sync",
                     **({"Authorization": "Bearer " + TOK} if TOK else {})})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
                print(f"  {slug:45s} 200  -> {d['full_name']:45s} "
                      f"{(d.get('license') or {}).get('spdx_id')} "
                      f"{d.get('size')}KB {d.get('stargazers_count')}*")
        except urllib.error.HTTPError as e:
            print(f"  {slug:45s} HTTP {e.code}")
        except Exception as e:  # noqa: BLE001
            print(f"  {slug:45s} ERR {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
