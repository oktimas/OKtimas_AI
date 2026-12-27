#!/usr/bin/env python
"""Build the persistent repo911 knowledge index (offline, incremental).

Reading 200+ READMEs off a USB/D: store on every search cost 118 s (measured
2026-12-10). This builder parses each cloned curated index ONCE, stores the
entries in docs/repo911/INDEX.json, and records a fingerprint (path, mtime,
size) so later runs only re-parse repos whose README actually changed.

Usage
-----
    python scripts/repo911_build_index.py              # incremental
    python scripts/repo911_build_index.py --force      # re-parse everything
    python scripts/repo911_build_index.py --only 1,3
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT = ROOT / "docs" / "repo911" / "INDEX.json"
MAX_README_BYTES = 300_000
MAX_ENTRIES = 2_000
#: bump whenever the parsing logic changes, so the incremental cache re-parses.
#: (2026-12-15: parser v2 reads html anchors + blockquote/prose links after 159
#: repos indexed as empty despite containing hundreds of real links.)
PARSER_VERSION = "v3-2026-12-16"
PROSE_CHARS = 3_000


def prose_excerpt(text: str) -> str:
    """Plain, searchable excerpt for READMEs that are prose, not link lists.

    Measured 2026-12-16: 41 repos have a real README but zero curated links
    (ComfyUI nodes, NetHack, SDL …). Their value is the documentation itself,
    so we keep a cleaned excerpt that the fleet search can match.
    """
    body = re.sub(r"```.*?```", " ", text or "", flags=re.S)
    body = re.sub(r"!\[[^\]]{0,120}\]\([^)]{0,300}\)", " ", body)
    body = re.sub(r"\[([^\]]{1,120})\]\((https?://[^)\s]{4,300})\)", r"\1", body)
    body = re.sub(r"<[^>]{0,120}>", " ", body)
    body = re.sub(r"[#>*_`~|]+", " ", body)
    body = re.sub(r"\s+", " ", body).strip()
    return body[:PROSE_CHARS]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="")
    args = ap.parse_args()

    from brain import repo911_core as core

    cache: dict = {}
    if OUT.is_file() and not args.force:
        try:
            cache = json.loads(OUT.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            cache = {}

    only = {int(x) for x in args.only.replace(" ", "").split(",") if x} if args.only else set()
    rows = core.manifest()
    parsed = reused = skipped = failed = 0
    total_entries = 0
    t0 = time.perf_counter()

    for rec in rows:
        num = str(rec["number"])
        if only and rec["number"] not in only:
            continue
        if rec.get("upstream_gone"):
            cache[num] = {"number": rec["number"], "label": rec["label"],
                          "category": rec["category"], "url": rec["url"],
                          "skipped": "upstream gone", "entries": []}
            skipped += 1
            continue
        cdir = core.clone_dir(rec["number"])
        readme, source = core.content_path(rec["number"])
        if readme is None:
            skipped += 1
            continue
        try:
            st = readme.stat()
        except OSError:
            skipped += 1
            continue
        fingerprint = f"{PARSER_VERSION}|{readme}|{int(st.st_mtime)}|{st.st_size}|{source}"
        old = cache.get(num) or {}
        if old.get("fingerprint") == fingerprint and old.get("entries") is not None:
            reused += 1
            total_entries += len(old.get("entries", []))
            continue
        try:
            text = core._read_text(readme, max_bytes=MAX_README_BYTES)  # noqa: SLF001
        except Exception:  # noqa: BLE001
            failed += 1
            continue
        entries = core._parse_links(text, MAX_ENTRIES)  # noqa: SLF001
        cache[num] = {
            "number": rec["number"],
            "label": rec["label"],
            "category": rec["category"],
            "url": rec["url"],
            "readme": readme.name,
            "readme_source": source,
            "readme_bytes": len(text),
            "fingerprint": fingerprint,
            "entries": entries,
            # prose fallback so documentation-only repos are still searchable
            "text": "" if entries else prose_excerpt(text),
        }
        parsed += 1
        total_entries += len(entries)

    OUT.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    dt = time.perf_counter() - t0
    indexed = sum(1 for v in cache.values() if v.get("entries"))
    print(f"index -> {OUT} ({OUT.stat().st_size // 1024} KB)")
    print(f"parsed={parsed} reused={reused} skipped(no clone/readme)={skipped} failed={failed}")
    print(f"repos_with_entries={indexed} entries={total_entries} in {dt:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
