"""Stale canonical-slug filter (2026-12-22/23).

Older programme lists carry 171 slugs that no longer match GitHub:

  * 58 are old owner names that redirect to a repo already seeded in the
    manifest under its new slug (alias -> existing row, never duplicated);
  * 113 return HTTP 404 (repo gone), so they must never be seeded.

Data lives in brain/data/canon_gaps_171_aliases.json; the audit trail is
brain/data/canon_gaps_171_report.json.  The original list modules and
`canonical_slugs()` stay untouched — audits (consistency / reorder) filter
these stale slugs out with `filter_canon()`.
"""
from __future__ import annotations

import json
from pathlib import Path

_PATH = Path(__file__).resolve().parent / "data" / "canon_gaps_171_aliases.json"


def _load() -> tuple[dict, set, set]:
    try:
        data = json.loads(_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}, set(), set()
    aliases = {str(k).lower(): str(v.get("new", "")) for k, v in (data.get("aliases") or {}).items()}
    aliases = {k: v for k, v in aliases.items() if v}
    dead = {str(s).lower() for s in (data.get("dead") or [])}
    return aliases, dead, set(aliases)


_ALIASES, _DEAD, _ALIAS_OLD = _load()


def normalize_slug(slug: str) -> str:
    """Old owner slug -> current manifest slug, else the slug unchanged."""
    return _ALIASES.get(slug.lower(), slug)


def is_dead(slug: str) -> bool:
    """True when the slug no longer exists on GitHub (HTTP 404)."""
    return slug.lower() in _DEAD


def is_stale_alias(slug: str) -> bool:
    """True when the slug is an old owner name of a repo seeded under a new slug."""
    return slug.lower() in _ALIAS_OLD


def filter_canon(slugs) -> list:
    """Canon list without dead and old-alias slugs (deduped, order kept)."""
    out, seen = [], set()
    for s in slugs:
        if is_dead(s) or is_stale_alias(s):
            continue
        key = str(s).lower()
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out


__all__ = ["normalize_slug", "is_dead", "is_stale_alias", "filter_canon"]
