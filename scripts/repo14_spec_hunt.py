# -*- coding: utf-8 -*-
"""Targeted API evidence hunt for ONE repo (slow drives ke liye).

Kyun
    Poore clone ko walk karna slow drives par ghanton leta hai. Yahan sirf
    **candidate paths** check hote hain (10-20 exists + 1-2 file reads), jo
    ~1-2 s/repo me chalta hai.

Kya dhoondta hai
    1. OpenAPI/Swagger spec (authoritative) -> paths + methods count
    2. Framework route file (routes.js / urls.py / web.php / api.php / routes.rb)
       -> `repo14_api_extract.scan` sirf usi file par

Usage
  python scripts/repo14_spec_hunt.py --rows 45,47,56
  python scripts/repo14_spec_hunt.py --repo glpi-project/glpi --json
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import repo14_api_extract as extract  # noqa: E402
from batch14_license_check import rows as list_rows  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")

SPEC_PATHS = [
    "openapi.json", "openapi.yaml", "openapi.yml", "swagger.json", "swagger.yaml",
    "swagger.yml", "api/openapi.json", "api/openapi.yaml", "api/swagger.json",
    "docs/openapi.json", "docs/openapi.yaml", "doc/openapi.json",
    "public/openapi.json", "public/swagger.json", "static/openapi.json",
    "spec/openapi.json", "api-docs/swagger.json", "server/swagger.json",
]
ROUTE_PATHS = [
    "config/routes.js", "routes.js", "app/routes.js", "config/routes.rb",
    "urls.py", "app/urls.py", "routes/web.php", "routes/api.php",
    "config/routes.php", "src/routes.js", "server/routes.js", "index.js",
]


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else default
    except Exception:  # noqa: BLE001
        return default


def parse_spec(path):
    text = open(path, encoding="utf-8", errors="replace").read(2_000_000)
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml  # type: ignore
            data = yaml.safe_load(text)
        except Exception:  # noqa: BLE001
            return None
    else:
        try:
            data = json.loads(text)
        except Exception:  # noqa: BLE001
            return None
    if not isinstance(data, dict) or not isinstance(data.get("paths"), dict):
        return None
    eps = []
    for p, ops in data["paths"].items():
        if isinstance(ops, dict):
            for m in ops:
                if m.lower() in ("get", "post", "put", "patch", "delete"):
                    eps.append({"method": m.upper(), "path": p})
    return {"title": (data.get("info") or {}).get("title", ""),
            "endpoints": eps}


def hunt(root):
    out = {"spec": None, "routes": None, "checked": 0}
    for rel in SPEC_PATHS:
        path = os.path.join(root, rel)
        out["checked"] += 1
        if os.path.isfile(path):
            got = parse_spec(path)
            if got and got["endpoints"]:
                out["spec"] = {"file": rel, "count": len(got["endpoints"]),
                               "title": got["title"],
                               "sample": got["endpoints"][:12]}
                return out
    for rel in ROUTE_PATHS:
        path = os.path.join(root, rel)
        out["checked"] += 1
        if os.path.isfile(path):
            try:
                text = open(path, encoding="utf-8", errors="replace").read(400_000)
            except OSError:
                continue
            routes = []
            for kind, rx in extract.PATTERNS:
                for m in rx.finditer(text):
                    if len(m.groups()) == 2:
                        routes.append({"verb": m.group(1).upper(),
                                       "path": m.group(2), "kind": kind})
            if routes:
                out["routes"] = {"file": rel, "count": len(routes),
                                 "sample": routes[:15]}
                return out
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default="")
    ap.add_argument("--repo", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    cards = {k.lower(): v for k, v in load(CARDS, {}).items()}
    targets = []
    if args.repo:
        targets = [(None, args.repo)]
    else:
        wanted = {int(x) for x in args.rows.split(",") if x.strip().isdigit()}
        for num, repo in list_rows():
            if num in wanted:
                targets.append((num, repo))

    results = []
    for num, repo in targets:
        card = cards.get(repo.lower()) or {}
        root = card.get("clone_path") or ""
        if not root or not os.path.isdir(root):
            rec = {"num": num, "repo": repo, "error": "no clone"}
            results.append(rec)
            print("%-45s no clone" % repo, flush=True)
            continue
        got = hunt(root)
        rec = {"num": num, "repo": repo, "root": root, **got}
        results.append(rec)
        if got["spec"]:
            print("%-45s SPEC %-32s %d endpoints"
                  % (repo, got["spec"]["file"], got["spec"]["count"]), flush=True)
        elif got["routes"]:
            print("%-45s ROUTES %-30s %d routes"
                  % (repo, got["routes"]["file"], got["routes"]["count"]), flush=True)
        else:
            print("%-45s none (%d paths checked)" % (repo, got["checked"]),
                  flush=True)

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
