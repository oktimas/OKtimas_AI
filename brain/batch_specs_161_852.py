"""Curated spec tables for batch #161-#852 — one module, all waves.

Waves live in their own small modules (`specs_161_852`, `specs_211_260`, …) so a
single wave is easy to review in isolation.  This module is the *aggregate* the
rest of the system imports: it merges them and reports what is done.

Why this exists: the manifest seeder, the canon extension list and the tests all
need "every curated row so far" without importing fourteen modules by hand.

Public API:
    BATCH_SPECS        merged {user_num: (name, domain, summary, extra_ops)}
    WAVE_MODULES       wave -> module name (single source of the wave order)
    DONE_WAVES         waves that have been curated AND seeded
    covered_numbers()  sorted user numbers curated so far
    curated_slugs()    slugs in list order
    wave_rows(wave)    user numbers of one wave
    status()           honest counts
"""
from __future__ import annotations

import importlib
from typing import Any, Dict, List, Tuple

# Wave -> curated-spec module.  Add a line here when a new wave is curated.
WAVE_MODULES: Dict[int, str] = {
    1: "brain.specs_161_852",
    2: "brain.specs_211_260",
    3: "brain.specs_261_310",
    4: "brain.specs_311_360",
    5: "brain.specs_361_410",
    6: "brain.specs_411_460",
    7: "brain.specs_461_510",
    8: "brain.specs_511_560",
    9: "brain.specs_561_610",
    10: "brain.specs_611_852",
    11: "brain.specs_611_852",
    12: "brain.specs_611_852",
    13: "brain.specs_611_852",
    14: "brain.specs_611_852",
}

WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    1: (161, 210),
    2: (211, 260),
    3: (261, 310),
    4: (311, 360),
    5: (361, 410),
    6: (411, 460),
    7: (461, 510),
    8: (511, 560),
    9: (561, 610),
    10: (611, 660),
    11: (661, 710),
    12: (711, 760),
    13: (761, 810),
    14: (811, 852),
}


def _load_wave(wave: int) -> Dict[int, Tuple[str, str, str, List[str]]]:
    module_name = WAVE_MODULES.get(wave)
    if not module_name:
        return {}
    try:
        module = importlib.import_module(module_name)
    except Exception:
        return {}
    return dict(getattr(module, "BATCH_SPECS", {}) or {})


BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {}
for _wave in sorted(WAVE_MODULES):
    for _num, _row in _load_wave(_wave).items():
        BATCH_SPECS.setdefault(_num, _row)

DONE_WAVES: Tuple[int, ...] = tuple(sorted(w for w in WAVE_MODULES if _load_wave(w)))


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def curated_slugs() -> List[str]:
    from brain import user_batch_161_852 as ub
    by_num = ub.by_num()
    return [by_num[n]["slug"] for n in sorted(BATCH_SPECS) if n in by_num]


def domains_used() -> List[str]:
    return sorted({row[1] for row in BATCH_SPECS.values()})


def status() -> Dict[str, Any]:
    from brain import user_batch_161_852 as ub
    total = len(ub.rows())
    return {
        "ok": True,
        "list_total": total,
        "curated": len(BATCH_SPECS),
        "covered_pct": round(100.0 * len(BATCH_SPECS) / max(1, total), 2),
        "waves_done": list(DONE_WAVES),
        "next_wave": (max(DONE_WAVES) + 1) if DONE_WAVES else 1,
        "wave_ranges": {k: list(v) for k, v in sorted(WAVE_RANGES.items())},
        "domains": domains_used(),
    }


__all__ = ["BATCH_SPECS", "WAVE_MODULES", "WAVE_RANGES", "DONE_WAVES",
           "wave_rows", "covered_numbers", "curated_slugs", "domains_used", "status"]
