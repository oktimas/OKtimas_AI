"""Curated specs — 650h list, the 6 verified-existing new repos.

650h has 650 rows; GitHub verification found 154 exist, 148 already integrated,
leaving these 6.  Keys are the exact 650h numbers.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    32: ("Clean Code PHP", "code-quality",
         "PHP adaptation of the clean-code principles guide.", []),
    64: ("nand2tetris", "compiler",
         "Course materials for building a computer and OS from NAND gates up.", []),
    147: ("Supabase Examples", "database",
         "Official example projects for Supabase (auth, storage, realtime).", []),
    173: ("Electron Quick Start", "desktop-app",
         "Minimal Electron starter application.", []),
    188: ("Directus Examples", "baas-cms",
         "Example projects and integrations for the Directus data platform.", []),
    214: ("Llama Recipes", "model-family",
         "Official fine-tuning and inference recipes for Llama models.", []),
}

DONE_WAVES: Tuple[int, ...] = (26,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {26: (1, 650)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
