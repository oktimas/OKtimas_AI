# -*- coding: utf-8 -*-
"""Extract real API routes from a local repo clone (evidence, not guessing).

Kyun
    Kisi app ke HTTP endpoints "yaad se" likhna khatarnak hai — galat path,
    galat verb. Ye script clone ke andar asli route definitions dhoondta hai
    (Express/FastAPI/DRF/Laravel/Gin/Phoenix patterns) aur unhe file:line ke
    sath print karta hai. Adapter banane se pehle ye chalta hai.

Usage:
  python scripts/repo14_api_extract.py --slug plankanban/planka
  python scripts/repo14_api_extract.py --slug owner/repo --limit 40 --json
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLONE_ROOTS = [r"D:\OKTIMAS_REPOS", r"F:\OKTIMAS_REPOS"]

SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "dist", "build",
             "__pycache__", "vendor", "target", ".next", "coverage", "test",
             "tests", "__tests__", "spec", "docs", "_build", "public"}

PATTERNS = [
    # Express / Koa / Nest
    ("express", re.compile(r"""\b(?:router|app|server)\s*\.\s*(get|post|put|patch|delete)\s*\(\s*['"`](/[^'"`\s]{1,120})['"`]""", re.I)),
    # FastAPI / Flask
    ("fastapi", re.compile(r"""@\s*(?:app|router|bp|blueprint)\s*\.\s*(get|post|put|patch|delete)\s*\(\s*['"`](/[^'"`\s]{1,120})['"`]""", re.I)),
    # DRF / Django urlpatterns
    ("django", re.compile(r"""path\s*\(\s*['"`]((?:api|v1|v2)[^'"`\s]{0,120})['"`]""", re.I)),
    # Laravel
    ("laravel", re.compile(r"""Route::\s*(get|post|put|patch|delete)\s*\(\s*['"`](/[^'"`\s]{1,120})['"`]""", re.I)),
    # Gin / Fiber / Echo (Go)
    ("go", re.compile(r"""\.\s*(GET|POST|PUT|PATCH|DELETE)\s*\(\s*"([^"]{2,120})""")),
    # Rails
    ("rails", re.compile(r"""^\s*(get|post|put|patch|delete)\s+['"]([^'"]{2,120})['"]""", re.M)),
    # Sails.js route table:  'GET /api/projects': 'ProjectController/index'
    ("sails", re.compile(r"""['"](GET|POST|PUT|PATCH|DELETE)\s+(/[^'"]{2,120})['"]\s*:""")),
    # generic configs / docs tables:  GET /api/v1/thing
    ("generic", re.compile(r"""\b(GET|POST|PUT|PATCH|DELETE)\s+(/api/[A-Za-z0-9_:/{}\.\-]{2,110})""")),
]


def find_clone(slug):
    owner, _, repo = slug.partition("/")
    name = "%s__%s" % (owner, repo)
    for root in CLONE_ROOTS:
        path = os.path.join(root, name)
        if os.path.isdir(path):
            return path
    return ""


def scan(root, limit=200, max_files=4000):
    hits, files = [], 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            if not name.endswith((".py", ".js", ".ts", ".php", ".go", ".rb", ".java")):
                continue
            files += 1
            if files > max_files:
                return hits, files, True
            path = os.path.join(dirpath, name)
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read(300_000)
            except OSError:
                continue
            if "/api" not in text and "api/" not in text and "Route::" not in text:
                continue
            rel = os.path.relpath(path, root).replace("\\", "/")
            for kind, rx in PATTERNS:
                for m in rx.finditer(text):
                    line = text[:m.start()].count("\n") + 1
                    if len(m.groups()) == 2:
                        verb, path_s = m.group(1).upper(), m.group(2)
                    else:
                        verb, path_s = "GET", m.group(1)
                    if not path_s.startswith("/"):
                        path_s = "/" + path_s
                    hits.append({"verb": verb, "path": path_s, "file": rel,
                                 "line": line, "kind": kind})
                    if len(hits) >= limit:
                        return hits, files, False
    return hits, files, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = find_clone(args.slug)
    if not root:
        print("clone not found for %s (looked in %s)"
              % (args.slug, ", ".join(CLONE_ROOTS)))
        return 2
    hits, files, truncated = scan(root, limit=args.limit)
    uniq, seen = [], set()
    for hit in hits:
        key = (hit["verb"], hit["path"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(hit)
    if args.json:
        print(json.dumps({"slug": args.slug, "root": root, "files_scanned": files,
                          "truncated": truncated, "routes": uniq},
                         ensure_ascii=False, indent=1))
        return 0
    print("# %s  (%d files scanned, %d unique routes%s)"
          % (args.slug, files, len(uniq), ", scan capped" if truncated else ""))
    for hit in uniq:
        print("%-6s %-52s %s:%d  [%s]" % (hit["verb"], hit["path"], hit["file"],
                                          hit["line"], hit["kind"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
