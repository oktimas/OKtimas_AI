# -*- coding: utf-8 -*-
"""Probe candidate repos for an OpenAPI/Swagger spec or route file (raw GitHub).

Prints, per repo, which candidate paths exist and the first bytes so an adapter
can be written against a REAL contract instead of a guess.
Usage: python scripts/probe_api_specs.py owner/repo [owner/repo ...]
"""
import re
import sys
import urllib.error
import urllib.request

CANDIDATES = [
    "openapi.json", "openapi.yaml", "openapi.yml", "swagger.json",
    "docs/openapi.json", "docs/openapi.yaml", "api/openapi.json",
    "api/openapi.yaml", "backend/openapi.json", "public/openapi.json",
    "server/openapi.json", "internal/openapi.json",
]
BRANCHES = ["main", "master"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.read(4000).decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception as exc:  # noqa: BLE001
        return 0, str(exc)[:80]


def main():
    for repo in sys.argv[1:]:
        print("=" * 10, repo)
        hits = 0
        for branch in BRANCHES:
            for cand in CANDIDATES:
                url = "https://raw.githubusercontent.com/%s/%s/%s" % (repo, branch, cand)
                status, body = get(url)
                if status == 200 and body.strip():
                    hits += 1
                    paths = re.findall(r'"/(?:api/)?[A-Za-z0-9_{}/\-\.]+"', body)[:25]
                    print("  FOUND %s@%s  %d bytes, %d paths" %
                          (cand, branch, len(body), len(paths)))
                    for p in paths[:12]:
                        print("     ", p)
            if hits:
                break
        if not hits:
            print("  no spec found in candidates")


if __name__ == "__main__":
    main()
