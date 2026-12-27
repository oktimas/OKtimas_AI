"""Verified upstream renames — old `owner/repo` -> current canonical `owner/repo`.

GitHub redirects a renamed repository's old URL to its new home, and the
programme manifest already stores the canonical slug (another list, or the
url-check evidence, used the new name).  Batch trackers canonicalise through this
table so a renamed repo is never reported as "missing from the manifest".

The table is built from evidence, not guesses:

* every `brain/data/empire_batch_*_url_check.json` row with `status == "ok"`
  where GitHub's `full_name` differs from the listed `slug`
  (e.g. `facebook/prophet` -> `meta/prophet`, `explodinggradients/ragas` ->
  `vibrantlabsai/ragas`, `sciphi-ai/r2r` -> `ehl-markets/R2R`);
* `MANUAL` for renames proven outside the url-check files (kept minimal).

Nothing here invents a repo: an unknown slug is returned unchanged.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"

MANUAL: dict[str, str] = {
    # 650F list already carries the new owner; 905 list predates the move.
    "carlospolop/peass-ng": "peass-ng/peass-ng",
}


def _collect() -> dict[str, str]:
    out: dict[str, str] = {}
    for path in sorted(DATA.glob("empire_batch_*_url_check.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 - a torn evidence file is skipped, never guessed
            continue
        rows = data.get("rows") if isinstance(data, dict) else {}
        values = rows.values() if isinstance(rows, dict) else (rows or [])
        for row in values:
            if not isinstance(row, dict) or row.get("status") != "ok":
                continue
            listed = str(row.get("slug") or "").strip()
            full = str(row.get("full_name") or "").strip()
            if listed and full and listed.lower() != full.lower():
                out.setdefault(listed.lower(), full)
    return out


_CACHE: dict[str, str] | None = None


def renames() -> dict[str, str]:
    """old_slug_lower -> canonical slug (built from evidence, cached)."""
    global _CACHE
    if _CACHE is None:
        table = _collect()
        for old, new in MANUAL.items():
            table.setdefault(old.lower(), new)
        _CACHE = table
    return _CACHE


def canonical(slug: str) -> str:
    """Current canonical slug for a possibly-renamed upstream (case-insensitive key)."""
    if not slug:
        return slug
    return renames().get(str(slug).strip().lower(), slug)


def is_renamed(slug: str) -> bool:
    return str(slug).strip().lower() in renames()


# Static view for callers that want a plain dict (computed on import, once).
RENAMES: dict[str, str] = renames()

__all__ = ["RENAMES", "MANUAL", "renames", "canonical", "is_renamed"]
