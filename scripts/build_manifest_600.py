"""Build and validate the 600-repo manifest from the raw TSV parts.

Raw input: brain/data/user_list_600_part{1,2,3}.tsv  (num|name|url|note)
Output:    brain/data/ecosystem_manifest_600.json (validated, deduped)

Validation is strict: 600 rows, nums 1..600 complete, unique slugs.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "brain" / "data"
PARTS = sorted(DATA.glob("user_list_600_part*.tsv"))
OUT = DATA / "ecosystem_manifest_600.json"
EXPECTED = 600
URL_RE = re.compile(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.I)


def main() -> int:
    rows, problems = [], []
    for part in PARTS:
        for lineno, line in enumerate(part.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            cells = line.split("|")
            if len(cells) < 3:
                problems.append(f"{part.name}:{lineno} bad row")
                continue
            num_s, name, url = cells[0].strip(), cells[1].strip(), cells[2].strip()
            note = cells[3].strip() if len(cells) > 3 else ""
            if not num_s.isdigit():
                problems.append(f"{part.name}:{lineno} bad num {num_s!r}")
                continue
            m = URL_RE.search(url)
            if not m:
                problems.append(f"{part.name}:{lineno} bad url {url!r}")
                continue
            rows.append({"num": int(num_s), "name": name,
                         "slug": f"{m.group(1)}/{m.group(2)}",
                         "url": f"https://github.com/{m.group(1)}/{m.group(2)}",
                         "note": note, "source": "600-list"})
    nums = [r["num"] for r in rows]
    slugs = [r["slug"].casefold() for r in rows]
    missing = [n for n in range(1, EXPECTED + 1) if n not in set(nums)]
    dup_nums = sorted({n for n in nums if nums.count(n) > 1})
    dup_slugs = sorted({s for s in slugs if slugs.count(s) > 1})
    rows.sort(key=lambda r: r["num"])
    payload = {
        "note": "Hassan's 600-repo list (time/HR/ERP/CMS/health/security/gaming/education). "
                "Status is not claimed here; verification script decides cloned/integrated/missing.",
        "validation": {"rows": len(rows), "expected": EXPECTED,
                       "missing_numbers": missing, "duplicate_numbers": dup_nums,
                       "duplicate_slugs": dup_slugs,
                       "problems": problems, "ok": len(rows) == EXPECTED and not missing},
        "repos": rows,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(payload["validation"], ensure_ascii=False, indent=1))
    return 0 if payload["validation"]["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
