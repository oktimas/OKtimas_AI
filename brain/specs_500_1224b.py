"""Curated specs — Hassan's 2026-12-24 500-list (list_id 500_1224b).

Source of truth: `brain/data/empire_user_list_500_1224b.txt` — 500 rows, exact
order, never renumbered, never edited. SHA-256 pinned below.

Every row is live-verified on GitHub (`brain/data/empire_user_list_500_1224b_audit.json`).
Rows already owned by an earlier list/wave are reused and never re-integrated;
their records stay in `brain/data/empire_batch_500_1224b_reused.json`. New rows
are curated from the repo's own GitHub description + topics + language into
`brain/data/empire_batch_500_1224b_specs.json` (keys = Hassan's row numbers).

Nothing upstream is copied: each repo becomes a native adapter module through
the OKTIMAS manifest + empire factory (licence attribution only). AGPL/GPL
repos stay adapter-only, no upstream source is vendored.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

LIST_ID = "500_1224b"
COUNT = 500
SHA256 = "5f4572a06d636cb3cc663c160b00eed29bc0c1c06990b77dc7a32d8e2cf4fd07"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_NEW_FILE = _DATA_DIR / "empire_batch_500_1224b_specs.json"
_REUSED_FILE = _DATA_DIR / "empire_batch_500_1224b_reused.json"
_STATS_FILE = _DATA_DIR / "empire_batch_500_1224b_stats.json"

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {}
try:
    _raw = json.loads(_NEW_FILE.read_text(encoding="utf-8"))
    for _num, _row in _raw.items():
        BATCH_SPECS[int(_num)] = (str(_row[0]), str(_row[1]), str(_row[2]),
                                   list(_row[3] or []))
except Exception:  # pragma: no cover - missing side-file must not crash imports
    BATCH_SPECS = {}

REUSED_ROWS: List[dict] = []
try:
    REUSED_ROWS = json.loads(_REUSED_FILE.read_text(encoding="utf-8"))
except Exception:
    REUSED_ROWS = []

STATS: dict = {}
try:
    STATS = json.loads(_STATS_FILE.read_text(encoding="utf-8"))
except Exception:
    STATS = {}

NOT_VERIFIED: List[str] = list(STATS.get("not_verified") or [])
EXCLUDED: List[dict] = list(STATS.get("excluded") or [])


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def reused_numbers() -> List[int]:
    return sorted(int(r["num"]) for r in REUSED_ROWS if "num" in r)


def excluded_numbers() -> List[int]:
    return sorted(int(r["num"]) for r in EXCLUDED if "num" in r)


__all__ = ["LIST_ID", "COUNT", "SHA256", "BATCH_SPECS", "REUSED_ROWS",
           "STATS", "NOT_VERIFIED", "EXCLUDED",
           "covered_numbers", "reused_numbers", "excluded_numbers"]
