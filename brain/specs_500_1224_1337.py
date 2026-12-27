"""Curated specs — Hassan's 2026-12-24 13:37 500-list (list_id 500_1224_1337).

Source of truth: `brain/data/empire_user_list_500_1224_1337.txt` — 500 rows,
exact order, never renumbered, never edited. SHA-256 pinned below.

Every row was checked live on GitHub
(`brain/data/empire_user_list_500_1224_1337_audit.json`). Rows already owned
by an earlier list are reused and never re-integrated; their records stay in
`brain/data/empire_batch_500_1224_1337_reused.json`. New rows are curated
from the repo's own GitHub description + topics + language into
`brain/data/empire_batch_500_1224_1337_specs.json` (keys = Hassan's row numbers).

Rows that fail live verification are recorded honestly in the stats
(`not_verified`) and never invented or integrated blindly.

Nothing upstream is copied: each repo becomes a native adapter module through
the OKTIMAS manifest + empire factory (licence attribution only). AGPL/GPL
repos stay adapter-only, no upstream source is vendored.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

LIST_ID = "500_1224_1337"
COUNT = 500
SHA256 = "6747b2c61881aa5a41ec6761a0d47dc99bbfbc103d9f66694f62040dd1594c0b"

_NEW_FILE = Path(__file__).resolve().parent / "data" / "empire_batch_500_1224_1337_specs.json"
_REUSED_FILE = Path(__file__).resolve().parent / "data" / "empire_batch_500_1224_1337_reused.json"
_STATS_FILE = Path(__file__).resolve().parent / "data" / "empire_batch_500_1224_1337_stats.json"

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
