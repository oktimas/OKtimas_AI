"""User list #500d18 — Hassan's 500-repo list (pasted 2026-12-18), verified-new rows.

Source of truth: `brain/data/empire_user_list_500_2026-12-18.txt` — 500 rows,
exact order, never renumbered, never edited
(SHA-256 79be48a9722553527a99192c7c51c191f6037aa8f69cc41a435b99ffee0d5f04).

Coverage audit (`python scripts/audit_user_list_500d18.py`, 2026-12-19):
of the 500 rows, 195 were already canonical + spec'd + module'd by earlier
lists (never integrated twice), 305 are new.  This list is being integrated in
Hassan's requested batches of 15 rows; every row is GitHub-verified by
`scripts/audit_list_repos.py` before a slug is trusted here.  Rows that are
already owned by an earlier list stay out of `LESSON_SLUGS` — canon dedupes,
nothing is dropped from the list file.

Rows are hand-curated against the house schema in `brain/specs_500d18.py`; the
source of truth stays the list file above.
"""
from __future__ import annotations

LIST_ID = "500d18"
COUNT = 500
SHA256 = "79be48a9722553527a99192c7c51c191f6037aa8f69cc41a435b99ffee0d5f04"

LESSON_SLUGS: tuple[str, ...] = (
    # batch 1 — rows 1-15, the 11 verified-new ones
    'morluto/rea',
    'mattpocock/skills',
    'obra/superpowers',
    'affaan-m/ECC',
    'deepseek-ai/deepseek-harness',
    'NousResearch/hermes-agent',
    'anomalyco/opencode',
    'DietrichGebert/ponytail',
    'ultraworkers/claw-code',
    'stablyai/orca',
    'msitarzewski/agency-agents',
    # batch 2 — rows 16-30, the 6 verified-new ones
    'farion1231/cc-switch',
    'Graphify-Labs/graphify',
    'garrytan/gstack',
    'VoltAgent/awesome-design-md',
    'Leonxlnx/taste-skill',
    'earendil-works/pi',
)

#: Later batches (3+) appended by `scripts/pipeline_500d18_batch.py`, one slug
#: per line, deduped against the curated tuple above.
from pathlib import Path as _Path  # noqa: E402

_AUTO_SLUGS_FILE = _Path(__file__).resolve().parent / "data" / "empire_batch_500d18_generated_slugs.txt"
try:
    if _AUTO_SLUGS_FILE.is_file():
        _seen = {s.lower() for s in LESSON_SLUGS}
        _extra = []
        for _line in _AUTO_SLUGS_FILE.read_text(encoding="utf-8").splitlines():
            _slug = _line.strip()
            if _slug and not _slug.startswith("#") and _slug.lower() not in _seen:
                _seen.add(_slug.lower())
                _extra.append(_slug)
        LESSON_SLUGS = LESSON_SLUGS + tuple(_extra)
except Exception:  # pragma: no cover - additive only
    pass
