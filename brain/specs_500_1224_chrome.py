"""Curated specs — Hassan's 2026-12-24 500-list (list_id 500_1224_chrome).

Source of truth: `brain/data/empire_user_list_500_1224_chrome.txt` — 500 rows,
exact order, never renumbered, never edited. SHA-256 pinned below.

Every row was checked live on GitHub
(`brain/data/empire_user_list_500_1224_chrome_audit.json`). Rows already owned
by an earlier list are reused and never re-integrated; their records stay in
`brain/data/empire_batch_500_1224_chrome_reused.json`. New rows are curated
from the repo's own GitHub description + topics + language into
`brain/data/empire_batch_500_1224_chrome_specs.json` (keys = Hassan's row numbers).

One row is recorded honestly and NOT integrated blindly:
  * `Gentoro-OneMCP/onemcp` — HTTP 404 on GitHub (dead/removed); reported as
    not-verified, never invented.

Nothing upstream is copied: each repo becomes a native adapter module through
the OKTIMAS manifest + empire factory (licence attribution only). AGPL/GPL
repos stay adapter-only, no upstream source is vendored.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

LIST_ID = "500_1224_chrome"
COUNT = 500
SHA256 = "4f425344ccf1980d5f9e7a9a4f6cbe35c4fcbe4d8ad1c891cf07711ed619f6a7"

_NEW_FILE = Path(__file__).resolve().parent / "data" / "empire_batch_500_1224_chrome_specs.json"
_REUSED_FILE = Path(__file__).resolve().parent / "data" / "empire_batch_500_1224_chrome_reused.json"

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


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def reused_numbers() -> List[int]:
    return sorted(int(r["num"]) for r in REUSED_ROWS if "num" in r)


__all__ = ["LIST_ID", "COUNT", "SHA256", "BATCH_SPECS", "REUSED_ROWS",
           "covered_numbers", "reused_numbers"]
