# -*- coding: utf-8 -*-
"""Fetch a remote OpenAPI JSON, save it, and print a compact endpoint summary."""
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    url = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else "spec.json"
    req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    out = os.path.join(ROOT, "brain", "data", name)
    with open(out, "wb") as fh:
        fh.write(raw)
    spec = json.loads(raw.decode("utf-8"))
    paths = spec.get("paths") or {}
    print("saved:", out, len(raw), "bytes")
    print("title:", (spec.get("info") or {}).get("title"),
          "| version:", (spec.get("info") or {}).get("version"))
    print("securitySchemes:", list(((spec.get("components") or {})
                                   .get("securitySchemes") or {}).keys()))
    print("basePath/servers:", spec.get("servers") or spec.get("basePath"))
    print("paths:", len(paths))
    for path, ops in list(paths.items())[:40]:
        methods = ",".join(sorted(k.upper() for k in ops if k in
                                  ("get", "post", "put", "patch", "delete")))
        print("  %-52s %s" % (path, methods))


if __name__ == "__main__":
    main()
