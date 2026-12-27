"""Curated specs — 650p + 650v11, the 3 verified-existing new repos.

Verification (scripts/audit_list_repos.py):
    650p  :   1 of 650 rows exists on GitHub  (#270 SeaORM Pro)
    650v11:  16 of 650 exist; 14 already integrated, 2 new (#21 MemGPT, #71 Agents)

The other ~1,280 rows across these two lists are wishlist names that were never
real repositories.  They are reported as missing, never seeded.

Keys are the EXACT numbers from each list file.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS_650P: Dict[int, Tuple[str, str, str, List[str]]] = {
    270: ("SeaORM Pro", "database",
          "Commercial admin-panel layer for the SeaORM Rust ORM.", []),
}

BATCH_SPECS_650V11: Dict[int, Tuple[str, str, str, List[str]]] = {
    21: ("MemGPT", "agent-sdk",
         "Long-term-memory agent framework with tiered memory (now Letta).", []),
    71: ("Agents", "agent-sdk",
         "Agent runtime and API used by the LibreChat stack.", []),
}

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = dict(BATCH_SPECS_650V11)

DONE_WAVES: Tuple[int, ...] = (25,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {25: (1, 650)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "BATCH_SPECS_650P", "BATCH_SPECS_650V11",
           "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
