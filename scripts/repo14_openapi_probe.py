# -*- coding: utf-8 -*-
"""Find authoritative API specs (OpenAPI / Swagger) inside local clones.

Kyun
    Regex se routes dhoondna adhoora hai (PHP/Java frameworks chhoot jate hain).
    Bohat se self-hosted apps apne clone me hi `openapi.json`, `swagger.yaml`,
    `swagger.json`, `api-spec` ship karte hain — wo **authoritative** hain:
    paths + methods + params sab wahan likhe hote hain.

Output: docs/repo14_openapi_2026-12-10.json  (+ human summary print)

Usage:
  python scripts/repo14_openapi_probe.py --limit 60
  python scripts/repo14_openapi_probe.py            # sab cloned rows
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from batch14_license_check import rows as list_rows  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
REBUILD = os.path.join(ROOT, "brain", "data", "repo_cards.rebuild.json")
LINKS = os.path.join(ROOT, "docs", "repo14_links_2026-12-10.json")
OUT = os.path.join(ROOT, "docs", "repo14_openapi_2026-12-10.json")
JOURNAL = os.path.join(ROOT, "docs", "repo14_openapi_2026-12-10.jsonl")

SPEC_NAMES = re.compile(
    r"(openapi|swagger|api-spec|apispec|api_spec|redoc).*\.(json|ya?ml)$", re.I)
SKIP_DIRS = {".git", "node_modules", "vendor", "__pycache__", "dist", "build",
             "coverage", ".venv", "venv", "target", "_build"}
HTTP_METHODS = ("get", "post", "put", "patch", "delete", "head", "options")


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def load_journal():
    out = {}
    if not os.path.exists(JOURNAL):
        return out
    with open(JOURNAL, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            out[rec.get("num")] = rec
    return out


def find_specs(root, max_files=6000):
    found, seen = [], 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            seen += 1
            if seen > max_files:
                return found
            if SPEC_NAMES.search(name):
                path = os.path.join(dirpath, name)
                try:
                    size = os.path.getsize(path)
                except OSError:
                    continue
                if 200 < size < 8_000_000:
                    found.append(path)
    return found


def parse_spec(path):
    """Return (title, version, endpoints[]) from an OpenAPI/Swagger file."""
    text = ""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read(3_000_000)
    except OSError:
        return None
    data = None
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
    if not isinstance(data, dict):
        return None
    paths = data.get("paths")
    if not isinstance(paths, dict) or not paths:
        return None
    endpoints = []
    for raw_path, ops in paths.items():
        if not isinstance(ops, dict):
            continue
        for method, spec in ops.items():
            if method.lower() not in HTTP_METHODS or not isinstance(spec, dict):
                continue
            endpoints.append({"method": method.upper(), "path": raw_path,
                              "summary": (spec.get("summary") or "")[:80],
                              "write": method.lower() != "get"})
    info = data.get("info") or {}
    return {"title": info.get("title") or "", "version": info.get("version") or "",
            "openapi": data.get("openapi") or data.get("swagger") or "",
            "endpoints": endpoints}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    dead = {r["num"] for r in load(LINKS, []) if r.get("status") == 404}
    cards = load(CARDS, {})
    rebuilt = load(REBUILD, {})
    best = rebuilt if len(rebuilt) > len(cards) else cards
    best = {k.lower(): v for k, v in best.items()}
    done = load_journal()
    out = list(done.values())

    with open(JOURNAL, "a", encoding="utf-8") as jh:
        for num, repo in list_rows():
            if num in dead or num in done:
                continue
            card = best.get(repo.lower()) or {}
            root = card.get("clone_path") or ""
            if not card.get("present") or not os.path.isdir(root):
                continue
            specs = []
            for path in find_specs(root)[:3]:
                parsed = parse_spec(path)
                if not parsed or not parsed["endpoints"]:
                    continue
                specs.append({"file": os.path.relpath(path, root).replace("\\", "/"),
                              "title": parsed["title"],
                              "api_version": parsed["openapi"],
                              "endpoints": len(parsed["endpoints"]),
                              "sample": parsed["endpoints"][:10]})
            rec = {"num": num, "repo": repo, "root": root, "specs": specs,
                   "endpoint_total": sum(s["endpoints"] for s in specs)}
            out.append(rec)
            jh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            jh.flush()
            if specs:
                print("%3d %-42s specs=%d endpoints=%d (%s)"
                      % (num, repo, len(specs), rec["endpoint_total"],
                         ", ".join(s["file"] for s in specs[:2])), flush=True)
            if args.limit and len(out) >= args.limit:
                break

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    with_specs = [r for r in out if r["specs"]]
    print("scanned=%d with_specs=%d -> %s" % (len(out), len(with_specs), OUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
