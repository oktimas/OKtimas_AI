"""Coverage audit for Hassan's thirteenth list (500 rows, 2026-12-18).

Read-only. Answers honestly, per repo row: is it already canonical, does it
already have a spec row, does its native module exist, is it cloned/carded?

Usage:
    python scripts/audit_user_list_500d18.py [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_2026-12-18.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CARDS_FILE = ROOT / "brain" / "data" / "repo_cards.json"


def parse_list(path: Path) -> dict[int, str]:
    out: dict[int, str] = {}
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) >= 2 and parts[0].strip().isdigit():
            out[int(parts[0].strip())] = parts[1].strip()
    return out


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def ident(slug: str) -> str:
    from brain.programme_canon import module_name
    return module_name(slug)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(ROOT / "brain" / "data" / "empire_batch_500d18_audit.json"))
    args = ap.parse_args()

    rows = parse_list(LIST_FILE)
    print("list rows parsed: %d (expect 500)" % len(rows))

    from brain import programme_canon as canon
    canon_slugs = canon.canonical_slugs()
    canon_set = {s.lower() for s in canon_slugs}

    manifest = load_json(SPECS_FILE, []) or []
    spec_by_slug = {str(r.get("slug", "")).lower(): r for r in manifest}

    cards = load_json(CARDS_FILE, {}) or {}
    if isinstance(cards, dict):
        card_keys = {k.lower(): v for k, v in cards.items() if isinstance(v, dict)}
    else:
        card_keys = {str(r.get("slug", "")).lower(): r for r in cards if isinstance(r, dict)}

    brain_dir = ROOT / "brain"
    out = []
    for num in sorted(rows):
        slug = rows[num]
        key = slug.lower()
        spec = spec_by_slug.get(key)
        mod = brain_dir / ("empire_%s_integration.py" % ident(slug))
        card = card_keys.get(key) or {}
        out.append({
            "num": num,
            "slug": slug,
            "canonical": key in canon_set,
            "spec": bool(spec),
            "spec_num": (spec or {}).get("num"),
            "module": mod.exists(),
            "carded": bool(card),
            "clone_path": (card or {}).get("clone_path", ""),
            "license": (spec or {}).get("license") or (card or {}).get("license", ""),
        })

    n = len(out)
    canonical = sum(1 for r in out if r["canonical"])
    spec = sum(1 for r in out if r["spec"])
    module = sum(1 for r in out if r["module"])
    cloned = sum(1 for r in out if r["clone_path"])
    summary = {
        "list": str(LIST_FILE.name),
        "rows": n,
        "canonical": canonical,
        "spec_rows": spec,
        "native_modules": module,
        "cloned": cloned,
        "new_rows": sum(1 for r in out if not r["spec"]),
        "canon_total": len(canon_slugs),
    }
    print(json.dumps(summary, indent=1))
    print("\n-- new (no spec row) --")
    for r in out:
        if not r["spec"]:
            print("%3d %-60s canon=%s mod=%s" % (r["num"], r["slug"], r["canonical"], r["module"]))
    Path(args.json).write_text(json.dumps({"summary": summary, "rows": out}, indent=1),
                               encoding="utf-8")
    print("\nwritten: %s" % args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
