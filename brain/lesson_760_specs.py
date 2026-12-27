"""Curated spec table for Hassan's Batch 13 repo list (760 rows, 2026-12-06).

Rows live in four part modules so each file stays reviewable:

    lesson_760_specs_a  # ~191 slugs
    lesson_760_specs_b1 # ~65 slugs
    lesson_760_specs_b2 # ~106 slugs
    lesson_760_specs_c  # ~175 slugs

Each row is slug -> (domain, summary).  Domains are validated against
`brain.empire_repos.DOMAIN_OPS`.
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from brain import lesson_760_specs_a as _a
from brain import lesson_760_specs_b1 as _b1
from brain import lesson_760_specs_b2 as _b2
from brain import lesson_760_specs_c as _c

EXPECTED_COUNT = 537

SPECS: Dict[str, Tuple[str, str]] = {}
for _part in (_a, _b1, _b2, _c):
    for _slug, _row in _part.SPECS.items():
        if _slug in SPECS:
            raise RuntimeError("duplicate curated slug %s across spec parts" % _slug)
        SPECS[_slug] = _row


def batch_rows() -> List[Dict[str, Any]]:
    return [{"slug": s, "domain": SPECS[s][0], "summary": SPECS[s][1]} for s in SPECS]


def domains_used() -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for domain, _summary in SPECS.values():
        counts[domain] = counts.get(domain, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: -kv[1]))


def status() -> Dict[str, Any]:
    from brain.user_batch_760 import rows as _rows
    wanted = {r["slug_lower"] for r in _rows()}
    covered = {s.lower() for s in SPECS}
    missing = sorted(wanted - covered)
    short = [s for s, (_d, summ) in SPECS.items() if len(summ.strip()) < 24 or len(summ.split()) < 4]
    return {
        "curated": len(SPECS),
        "expected": EXPECTED_COUNT,
        "missing_slugs": missing,
        "too_short_summaries": short,
        "domains": len(domains_used()),
    }


__all__ = ["SPECS", "EXPECTED_COUNT", "batch_rows", "domains_used", "status"]
