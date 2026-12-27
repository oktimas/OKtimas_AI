#!/usr/bin/env python3
"""Ad-hoc check: does a slug exist on GitHub *right now*? (diagnostic tool)

Prints `OK full_name stars` or `FAIL <status>` for every argument, reading the
token from `.env` exactly like the batch verifier does.

Run: python scripts/check_github_slugs.py owner/repo owner2/repo2 ...
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def token() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def main(argv: list[str]) -> int:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "oktimas-repo-sync"}
    tok = token()
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    for slug in argv:
        req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.load(resp)
                print(f"OK   {slug} -> {data.get('full_name')} stars={data.get('stargazers_count')}")
        except urllib.error.HTTPError as exc:
            print(f"FAIL {slug} http={exc.code}")
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {slug} {type(exc).__name__}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
