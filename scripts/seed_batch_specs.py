"""Generic seeder: add a curated spec module's rows to the manifest.

One seeder for every future batch, instead of one script per list.  It applies
the house rules:

  * never invent: the user number must exist in the list file
  * never duplicate: a slug already in the manifest is reused, not re-added
  * never seed a repo that does not exist (when an audit file is given)
  * canonical order is rebuilt afterwards, so manifest == canon prefix
  * licence comes from the audit file; unknown stays `unverified`

Usage
    python scripts/seed_batch_specs.py --specs brain.specs_1189_gaps_a \
        --list brain/data/_gaps_1189.txt --list-id gaps_1189 --audit brain/data/_gaps_1189_audit.json --dry-run
    (drop --dry-run to write)
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
BAK_FILE = ROOT / "brain" / "data" / "empire_specs.bak.json"
CANON_FILE = ROOT / "brain" / "data" / "empire_canonical_slugs.json"
SAFE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def parse_list(path: Path) -> dict:
    out = {}
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return out
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\t+|\|", line)
        if len(parts) < 2:
            continue
        num_raw = parts[0].strip()
        slug = ""
        for part in parts[1:]:
            tok = part.strip()
            m = re.search(r"github\.com[/:]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", tok)
            if m:
                slug = "%s/%s" % (m.group(1), m.group(2))
                break
            if SAFE.match(tok):
                slug = tok
                break
        if slug and num_raw.isdigit():
            out[int(num_raw)] = slug
    return out


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def atomic(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", required=True, help="module path, e.g. brain.specs_1189_gaps_a")
    ap.add_argument("--list", required=True)
    ap.add_argument("--list-id", required=True)
    ap.add_argument("--audit", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    specs = importlib.import_module(args.specs)
    batch = getattr(specs, "BATCH_SPECS", {})
    by_num = parse_list(Path(args.list))
    audit = {}
    if args.audit:
        for row in load_json(Path(args.audit), []) or []:
            if isinstance(row, dict) and row.get("slug"):
                audit[str(row["slug"]).lower()] = row

    curated, skipped_missing = [], []
    for num in sorted(batch):
        name, domain, summary, extra_ops = batch[num]
        slug = by_num.get(num)
        if not slug:
            skipped_missing.append(num)
            continue
        api = (audit.get(slug.lower(), {}) or {}).get("api", {}) if audit else None
        if audit and not (api or {}).get("ok"):
            skipped_missing.append(num)
            continue
        licence = str((api or {}).get("license_spdx") or "unverified")
        curated.append({
            "slug": slug, "name": name, "license": licence, "domain": domain,
            "summary": summary, "extra_ops": list(extra_ops),
            "license_verified": licence not in ("", "NONE", "NOASSERTION", "unverified"),
            "license_detail": str((api or {}).get("license_name") or ""),
            "link_status": "ok", "user_num": num, "list_id": args.list_id,
            "source": "curated batch %s" % args.list_id,
        })

    manifest = load_json(SPECS_FILE, []) or load_json(BAK_FILE, [])
    if not manifest:
        print("manifest missing")
        return 2
    have = {str(r.get("slug", "")).lower() for r in manifest}
    fresh = [r for r in curated if str(r["slug"]).lower() not in have]
    print("specs=%d resolved=%d new=%d already=%d unresolved=%d"
          % (len(batch), len(curated), len(fresh), len(curated) - len(fresh),
             len(skipped_missing)))
    for r in fresh[:8]:
        print("  + %-44s %-20s %s" % (r["slug"], r["domain"], r["license"]))
    if args.dry_run:
        print("dry run — nothing written")
        return 0

    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest}
    for r in fresh:
        by_slug[str(r["slug"]).lower()] = dict(r)
    try:
        from brain import programme_canon as canon
        order = [s.lower() for s in canon.canonical_slugs()]
    except Exception:
        order = []
    if order:
        out = [by_slug[s] for s in order if s in by_slug]
        out += [r for s, r in by_slug.items() if s not in set(order)]
    else:
        out = list(by_slug.values())
    for i, row in enumerate(out, 1):
        row["num"] = i
    atomic(BAK_FILE, out)
    atomic(SPECS_FILE, out)
    atomic(CANON_FILE, [{"num": i + 1, "slug": r.get("slug", ""), "name": r.get("name", "")}
                        for i, r in enumerate(out)])
    print("written: %d rows" % len(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
