"""Resolve pasted rows that 404'd against GitHub, using verified candidate slugs.

The paste contains renamed repositories (cartographer_ros lives under
`cartographer-project`, MoveIt 2 under `moveit`, ...).  Each candidate in
`brain/data/empire_lesson_760_corrections.json` is checked with the same API
call as the verifier; only a repository that really exists is accepted.  A row
that no candidate resolves stays unresolved and keeps its 404 evidence.

    python scripts/resolve_lesson_760_corrections.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "verify_lesson_760_repos", ROOT / "scripts" / "verify_lesson_760_repos.py")
verifier = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(verifier)  # type: ignore[union-attr]

EVIDENCE = ROOT / "brain" / "data" / "empire_lesson_760_repos.json"
CORRECTIONS = ROOT / "brain" / "data" / "empire_lesson_760_corrections.json"
REPORT = ROOT / "brain" / "data" / "empire_lesson_760_corrections_report.json"


def main() -> int:
    evidence = verifier._load()
    candidates = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
    report = []
    applied = 0
    for wrong, options in candidates.items():
        if wrong.startswith("_"):
            continue
        row = evidence.get(wrong.lower())
        if row is None or row.get("status") == "ok":
            report.append({"row": wrong, "outcome": "skipped", "why": "already resolved or not in paste"})
            continue
        chosen = None
        for option in options:
            if option.lower() in evidence and evidence[option.lower()].get("status") == "ok":
                chosen = option
                break
            result = verifier._get(option)
            if result["status"] == "ok":
                data = result["data"]
                lic = data.get("license") or {}
                evidence[option.lower()] = {
                    "slug": option, "order": row.get("order", 1 << 30), "status": "ok",
                    "full_name": data.get("full_name", option),
                    "license": lic.get("spdx_id") or "unverified",
                    "license_name": lic.get("name") or "",
                    "archived": bool(data.get("archived")),
                    "size_kb": data.get("size"), "stars": data.get("stargazers_count"),
                    "pushed_at": data.get("pushed_at"), "homepage": data.get("homepage") or "",
                    "description": (data.get("description") or "")[:300],
                    "corrected_from": wrong,
                }
                chosen = option
                break
            time.sleep(0.1)
        if chosen:
            row["superseded_by"] = chosen
            row["duplicate_of"] = chosen
            applied += 1
            report.append({"row": wrong, "outcome": "corrected", "to": chosen})
        else:
            report.append({"row": wrong, "outcome": "unresolved", "tried": options})
    verifier._save(evidence)
    verifier._write_list(evidence)
    REPORT.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("corrected %d · unresolved %d" % (applied, sum(1 for r in report if r["outcome"] == "unresolved")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
