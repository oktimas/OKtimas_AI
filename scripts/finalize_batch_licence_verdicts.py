"""Record the final, honest licence verdicts for the 6 repos that could not be resolved.

No licence is invented.  Three different truths are recorded:
  * `NONE`              — the repository has no licence file at all (all rights
                          reserved by default) -> code reuse is NOT allowed,
                          pattern-level integration only, and the user must decide.
  * `Custom/Other`      — a real but non-SPDX licence (OSMC Public License).
  * `repo_not_found`    — the URL in the user's list no longer resolves (404).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "brain" / "data" / "empire_batch_221_860_licenses.json"

VERDICTS = {
    "sourcegraph/sourcegraph": {
        "license": "unverified", "license_verified": False, "repo_not_found": True,
        "license_detail": "URL returns 404 — repo no longer public under this name "
                          "(Sourcegraph moved to a source snapshot repo); licence unconfirmed",
        "policy": "blocked",
    },
    "twopirllc/pandas-ta": {
        "license": "unverified", "license_verified": False, "repo_not_found": True,
        "license_detail": "URL returns 404 — repository removed by the author; licence unconfirmed",
        "policy": "blocked",
    },
    "salabim/salabim": {
        "license": "NONE", "license_verified": False,
        "license_detail": "no licence file in the repository root (checked main/master); "
                          "PyPI metadata claims MIT but there is no in-repo grant text",
        "policy": "blocked",
    },
    "OpenModelica/OpenModelica": {
        "license": "Custom/Other", "license_verified": False,
        "license_detail": "OSMC Public License (GPL-3 derived, OSMC-License.txt + "
                          "OSMC-Runtime-License.txt) — copyleft, attribution required",
        "policy": "copyleft-notice",
    },
    "tomnomnom/waybackurls": {
        "license": "NONE", "license_verified": False,
        "license_detail": "no licence file in the repository root — all rights reserved "
                          "by default, no reuse grant",
        "policy": "blocked",
    },
    "nlpxucan/WizardLM": {
        "license": "NONE", "license_verified": False,
        "license_detail": "no licence file in the repository root (dataset/model terms live "
                          "in the model cards, not the repo)",
        "policy": "blocked",
    },
}


def main() -> int:
    rows = json.loads(OUT.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in rows}
    updated = 0
    for slug, verdict in VERDICTS.items():
        record = by_slug.get(slug.lower())
        if not record:
            print("not in file:", slug)
            continue
        record.update(verdict)
        updated += 1
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(OUT)
    blocked = [s for s, v in VERDICTS.items() if v["policy"] == "blocked"]
    print("updated %d record(s)" % updated)
    print("blocked for code reuse (pattern-level only):", blocked)
    from collections import Counter
    print("licences:", Counter(r.get("license") for r in rows).most_common(25))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())