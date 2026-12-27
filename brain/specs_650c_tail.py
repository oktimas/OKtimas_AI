"""Curated specs — 650c list, the final 4 verified-existing gaps.

650c has 650 rows; GitHub verification found 88 exist, 84 already integrated,
leaving these 4.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    54: ("pytorch/data", "ml-framework",
         "PyTorch domain libraries for data loading and streaming datasets.", []),
    74: ("Terminal-Bench 2", "benchmark",
         "Benchmark of hard terminal tasks for coding agents.", []),
    106: ("Neo4j GenAI Python", "graph-database",
         "Neo4j package that adds vector and graph RAG helpers to the Python driver.", []),
    319: ("Invoice Ninja UI", "accounting",
         "Frontend application for the Invoice Ninja billing platform.", []),
}

DONE_WAVES: Tuple[int, ...] = (24,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {24: (1, 650)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
