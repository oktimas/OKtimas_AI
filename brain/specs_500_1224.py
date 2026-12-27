"""Curated specs — Hassan's 2026-12-24 500-list (paste 1, list_id 500_1224).

Restored after a concurrent-session filename collision on 2026-12-25:
the 490 new rows are rebuilt from the existing manifest rows; the list file is
the exact paste-1 reconstruction (SHA-256 f515faa3...).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

LIST_ID = "500_1224"
COUNT = 500
SHA256 = "f515faa3c60e68e8e9eff300a9ce24fbab35abbae288f335028989dd8987ae87"

_NEW_FILE = Path(__file__).resolve().parent / "data" / "empire_batch_500_1224_specs.json"
_REUSED_FILE = Path(__file__).resolve().parent / "data" / "empire_batch_500_1224_reused.json"

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {}
try:
    _raw = json.loads(_NEW_FILE.read_text(encoding="utf-8"))
    for _num, _row in _raw.items():
        BATCH_SPECS[int(_num)] = (str(_row[0]), str(_row[1]), str(_row[2]), list(_row[3] or []))
except Exception:
    BATCH_SPECS = {}

REUSED_ROWS: List[dict] = []
try:
    REUSED_ROWS = json.loads(_REUSED_FILE.read_text(encoding="utf-8"))
except Exception:
    REUSED_ROWS = []


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def reused_numbers() -> List[int]:
    return sorted(int(r["num"]) for r in REUSED_ROWS if "num" in r)


__all__ = ["LIST_ID", "COUNT", "SHA256", "BATCH_SPECS", "REUSED_ROWS",
           "covered_numbers", "reused_numbers"]
