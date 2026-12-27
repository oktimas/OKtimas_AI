"""Curated spec table for Hassan's fourth repo list (#1-#547, 2026-12-06).

Rows live in four part modules so each file stays reviewable:

    lesson_547_specs_a  #1-#140
    lesson_547_specs_b  #141-#280
    lesson_547_specs_c  #281-#420
    lesson_547_specs_d  #421-#547

Each row is (domain, summary).  Nothing is inferred at runtime: the numbers are
the user's numbers, and `tests/test_empire_batch_547.py` proves the table is
complete, unique, and mapped onto domains that really exist in
`brain.empire_repos.DOMAIN_OPS`.
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from brain import lesson_547_specs_a as _a
from brain import lesson_547_specs_b as _b
from brain import lesson_547_specs_c as _c
from brain import lesson_547_specs_d as _d

EXPECTED_COUNT = 547

SPECS: Dict[int, Tuple[str, str]] = {}
for _part in (_a, _b, _c, _d):
    for _num, _row in _part.SPECS.items():
        if _num in SPECS:
            raise RuntimeError("duplicate curated number %d across spec parts" % _num)
        SPECS[_num] = _row

DUPLICATES: List[int] = []


def batch_rows() -> List[Dict[str, Any]]:
    """Curated rows in user order (num, domain, summary)."""
    return [{"num": n, "domain": SPECS[n][0], "summary": SPECS[n][1]}
            for n in sorted(SPECS)]


def covered_user_numbers() -> List[int]:
    return sorted(SPECS)


def domains_used() -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for domain, _summary in SPECS.values():
        counts[domain] = counts.get(domain, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: -kv[1]))


def status() -> Dict[str, Any]:
    numbers = covered_user_numbers()
    gaps = [n for n in range(1, EXPECTED_COUNT + 1) if n not in SPECS]
    extra = [n for n in numbers if n < 1 or n > EXPECTED_COUNT]
    short = [n for n, (_d, s) in SPECS.items() if len(s.strip()) < 30]
    return {
        "curated": len(SPECS),
        "expected": EXPECTED_COUNT,
        "missing_numbers": gaps,
        "out_of_range": extra,
        "too_short_summaries": short,
        "duplicate_slugs": len(DUPLICATES),
        "domains": len(domains_used()),
    }
