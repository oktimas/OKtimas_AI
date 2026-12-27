"""Resolve licence truth for Hassan's sixth list (905 rows / 591 repos).

Reuses the audited resolver logic from `scripts/resolve_lesson_547_licenses.py`
(same policy, no guessing):

 1. GitHub API `/repos/{slug}` -> `license.spdx_id` (authoritative)
 2. API `/repos/{slug}/license` -> `license.spdx_id` (covers odd detection)
 3. Raw LICENSE / COPYING on the default branch, classified locally
 4. Otherwise the row stays `unverified` and says so

Output: brain/data/empire_lesson_905_licenses.json (written incrementally, so a
re-run resumes instead of restarting).

    python scripts/resolve_lesson_905_licenses.py --limit 20
    python scripts/resolve_lesson_905_licenses.py
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_905 as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_lesson_905_licenses.json"
_SRC = ROOT / "scripts" / "resolve_lesson_547_licenses.py"


def _load_resolver():
    spec = importlib.util.spec_from_file_location("_lic547", _SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


_r547 = _load_resolver()
resolve = _r547.resolve
TOKEN = _r547.TOKEN


def _load() -> dict:
    try:
        rows = json.loads(OUT.read_text(encoding="utf-8"))
        return {str(r["slug"]).lower(): r for r in rows if isinstance(r, dict)}
    except Exception:
        return {}


def _save(cache: dict) -> None:
    rows = sorted(cache.values(), key=lambda r: str(r.get("slug", "")).lower())
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, OUT)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    cache = _load()
    todo = [r for r in ub.repo_rows() if args.force or r["slug_lower"] not in cache]
    if args.limit:
        todo = todo[: args.limit]
    print("resolving %d repos (cached %d, token %s)" % (
        len(todo), len(cache), "yes" if TOKEN else "no"), flush=True)
    done = 0
    for row in todo:
        res = resolve(row["slug"])
        res["num"] = row["num"]
        res["domain"] = row["domain"]
        res["flag"] = row["flag"]
        cache[row["slug_lower"]] = res
        done += 1
        if done % 25 == 0:
            _save(cache)
            print("  %d/%d" % (done, len(todo)), flush=True)
        if res.get("license") == "RATE-LIMITED":
            print("rate limited after %d lookups — saving and stopping" % done, flush=True)
            break
    _save(cache)
    counts: dict = {}
    for row in cache.values():
        key = str(row.get("license", "?"))
        counts[key] = counts.get(key, 0) + 1
    print("saved %d rows to %s" % (len(cache), OUT.name))
    print("top licences: %s" % json.dumps(dict(sorted(counts.items(), key=lambda kv: -kv[1])[:15])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
