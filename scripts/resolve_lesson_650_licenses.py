"""Resolve licence truth for Hassan's seventh list (650 rows).

Policy (identical to every earlier batch, no guessing):

 1. the GitHub metadata already fetched by
    `scripts/verify_lesson_650_repos.py` (`brain/data/empire_lesson_650_github.json`)
    -> `license.spdx_id`, authoritative when GitHub resolved it;
 2. otherwise the audited resolver of batch #547 runs for that repo
    (`/repos/{slug}` -> `/license` -> raw LICENSE file classified locally);
 3. otherwise the row stays `unverified` and says so.

Output: brain/data/empire_lesson_650_licenses.json (incremental, resumes).

    python scripts/resolve_lesson_650_licenses.py --limit 20
    python scripts/resolve_lesson_650_licenses.py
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

from brain import user_batch_650 as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_lesson_650_licenses.json"
GH = ROOT / "brain" / "data" / "empire_lesson_650_github.json"
_SRC = ROOT / "scripts" / "resolve_lesson_547_licenses.py"

# licences that carry obligations if upstream source were ever copied.  OKTIMAS
# copies nothing (clean-room adapters), so these are *recorded* and flagged, not
# blocking; the seed step keeps the true id visible either way.
COPYLEFT = ("GPL-2.0", "GPL-3.0", "AGPL-3.0", "LGPL-2.1", "LGPL-3.0", "MPL-2.0",
            "AGPL", "LGPL", "GPL", "SSPL-1.0", "OSL-3.0", "EUPL-1.2", "CPAL-1.0")
PERMISSIVE = ("MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC",
              "Unlicense", "CC0-1.0", "BSL-1.0", "Zlib", "0BSD", "MS-PL")


def _load_resolver():
    spec = importlib.util.spec_from_file_location("_lic547", _SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def _gh_cache() -> dict:
    try:
        data = json.loads(GH.read_text(encoding="utf-8"))
        return {str(k).lower(): v for k, v in data.items()} if isinstance(data, dict) else {}
    except Exception:
        return {}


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

    gh = _gh_cache()
    resolver = None
    cache = _load()
    todo = [r for r in ub.repo_rows() if args.force or r["slug_lower"] not in cache]
    if args.limit:
        todo = todo[: args.limit]
    print("resolving %d repos (cached %d)" % (len(todo), len(cache)), flush=True)

    for row in todo:
        key = row["slug_lower"]
        meta = gh.get(key, {})
        status = int(meta.get("status") or 0)
        if status == 200 and str(meta.get("license", "")) not in ("", "NOASSERTION"):
            res = {"slug": row["slug"], "license": meta["license"], "verified": True,
                   "detail": str(meta.get("license_name") or meta["license"]),
                   "link_status": "archived" if meta.get("archived") else "ok"}
        elif status and status != 200:
            res = {"slug": row["slug"], "license": "NOT-FOUND", "verified": False,
                   "detail": "GitHub API status %s — repo missing or renamed" % status,
                   "link_status": "missing"}
        else:
            if resolver is None:
                resolver = _load_resolver()
            res = resolver.resolve(row["slug"])
        res["num"] = row["num"]
        res["domain"] = row["domain"]
        res["flag"] = row["flag"]
        lic = str(res.get("license", ""))
        res["copyleft"] = lic.startswith(COPYLEFT) or lic in COPYLEFT
        res["permissive"] = lic in PERMISSIVE
        cache[key] = res
        if len(cache) % 25 == 0:
            _save(cache)
            print("  %d/%d" % (len(cache), len(todo)), flush=True)

    _save(cache)
    counts: dict = {}
    for row in cache.values():
        key = str(row.get("license", "?"))
        counts[key] = counts.get(key, 0) + 1
    unverified = [r["slug"] for r in cache.values() if not r.get("verified")]
    print("saved %d rows to %s" % (len(cache), OUT.name))
    print("licences: %s" % json.dumps(dict(sorted(counts.items(), key=lambda kv: -kv[1]))))
    print("unverified: %d" % len(unverified))
    return 0


if __name__ == "__main__":
    sys.exit(main())
