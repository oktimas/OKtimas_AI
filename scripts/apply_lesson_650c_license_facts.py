"""Apply verified licence facts for Hassan's eighth list (list_id "650c").

Contract (pinned by `tests/test_empire_batch_650c.py`):

    license_verified is True  <=>  licence kisi ASLI file se parhi gayi
    license_source: "file"      raw LICENSE file read (scripts/resolve_lesson_650c_licenses.py)
                    | "git-show" clone ke andar se (git)
                    | "api-metadata" sirf GitHub ka summary (verified False)
                    | "none"      kuch bhi nahi (verified False)

Ye script ledger (`brain/data/empire_lesson_650c_licenses.json`) ko sach ka
source maanti hai aur usi se manifest upgrade karti hai. Ledger ke fields
(evidence, resolution_method) kabhi girnay nahi diye jate — merge hota hai.

    python scripts/apply_lesson_650c_license_facts.py --dry-run
    python scripts/apply_lesson_650c_license_facts.py
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650c as ub  # noqa: E402

SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
LEDGER = ROOT / "brain" / "data" / "empire_lesson_650c_licenses.json"
LIST_ID = "650c"

NOT_A_LICENCE = {"", "NOASSERTION", "NONE", "NOT-FOUND", "RATE-LIMITED", "unverified"}


def _ledger() -> dict:
    try:
        rows = json.loads(LEDGER.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}
    return {str(r.get("slug", "")).lower(): r for r in rows if isinstance(r, dict)}


def _merge_ledger(rows_by_slug: dict, ledger: dict) -> dict:
    """API facts se ledger banao, magar mojooda evidence kabhi na girao."""
    merged = dict(ledger)
    for key, row in rows_by_slug.items():
        api_spdx = str(row.get("license") or "").strip()
        has_api = api_spdx not in NOT_A_LICENCE
        rec = dict(merged.get(key) or {})
        rec.setdefault("slug", str(row["slug"]))
        rec["user_num"] = row["num"]
        rec["resolution"] = row["how"]
        rec["size_kb"] = row.get("size_kb", 0)
        rec["link_status"] = "archived" if row.get("archived") else "ok"
        if rec.get("license_source") == "file":
            rec["verified"] = True
        elif rec.get("license_source") == "git-show":
            rec["verified"] = True
        elif has_api:
            # API ne kuch bataya — record karo, magar "verified" ka dawa nahi
            rec.update({"license": api_spdx, "verified": False,
                        "license_source": "api-metadata",
                        "license_detail": str(rec.get("license_detail")
                                               or api_spdx),
                        "source": "GitHub API license.spdx_id (not file proof)"})
        else:
            rec.update({"license": "unverified", "verified": False,
                        "license_source": "none",
                        "license_detail": "no LICENSE file and no GitHub licence metadata"})
        merged[key] = rec
    return merged


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows_by_slug = {}
    for row in ub.repo_rows():
        rows_by_slug.setdefault(str(row["slug"]).lower(), row)

    ledger = _merge_ledger(rows_by_slug, _ledger())

    rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        print("manifest is not a list — refusing to touch it")
        return 2

    def want(rec: dict) -> dict:
        verified = bool(rec.get("verified"))
        source = str(rec.get("license_source") or "none")
        if not verified and source in ("file", "git-show"):
            source = "api-metadata" if str(rec.get("license")) not in NOT_A_LICENCE else "none"
        return {
            "license": str(rec.get("license") or "unverified"),
            "license_verified": verified,
            "license_detail": str(rec.get("license_detail") or ""),
            "license_source": source,
            "link_status": str(rec.get("link_status") or "ok"),
        }

    changed, same, missing = [], 0, []
    for spec in rows:
        if not isinstance(spec, dict) or str(spec.get("list_id")) != LIST_ID:
            continue
        rec = ledger.get(str(spec.get("slug", "")).lower())
        if not rec:
            missing.append(str(spec.get("slug")))
            continue
        fields = want(rec)
        if any(spec.get(k) != v for k, v in fields.items()):
            spec.update(fields)
            changed.append(str(spec.get("slug")))
        else:
            same += 1

    mine = [r for r in rows if isinstance(r, dict) and str(r.get("list_id")) == LIST_ID]
    verified = sum(1 for r in mine if r.get("license_verified"))
    src = Counter(str(r.get("license_source")) for r in mine)
    lic = Counter(str(r.get("license")) for r in mine)
    print(f"rows: {len(mine)} · upgraded {len(changed)} · already correct {same}"
          f" · no ledger fact {len(missing)}")
    print(f"verified (file/git proof): {verified}/{len(mine)} · source mix:"
          f" {json.dumps(dict(sorted(src.items(), key=lambda kv: -kv[1])))}")
    print("licence mix:", json.dumps(dict(sorted(lic.items(), key=lambda kv: -kv[1]))))

    if args.dry_run:
        print("dry-run: nothing written")
        for slug in changed[:10]:
            print("  ~", slug)
        return 0

    entries = sorted(ledger.values(), key=lambda r: str(r["slug"]).lower())
    tmp = LEDGER.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(entries, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LEDGER)
    print(f"ledger: {LEDGER.relative_to(ROOT)} ({len(entries)} slugs)")

    if not changed:
        print("manifest already up to date — not rewritten")
        return 0

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = SPECS_FILE.with_suffix(f".json.{stamp}")
    shutil.copy2(SPECS_FILE, backup)
    print(f"backup: {backup.name}")

    fresh = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    applied = 0
    for spec in fresh:
        if not isinstance(spec, dict) or str(spec.get("list_id")) != LIST_ID:
            continue
        rec = ledger.get(str(spec.get("slug", "")).lower())
        if not rec:
            continue
        spec.update(want(rec))
        applied += 1
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(fresh, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)
    print(f"manifest: {len(fresh)} rows ({applied} {LIST_ID} rows carry licence facts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
