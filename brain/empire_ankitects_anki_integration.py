"""Anki integration for OKTIMAS (1367/550) — learning-science.

Upstream : https://github.com/ankitects/anki
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | srs_schedule | retention_estimate | assessment_plan | curriculum_plan

What OKTIMAS does with it: Spaced-repetition flashcard system with scheduling algorithms.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1367, 'slug': 'ankitects/anki', 'name': 'Anki', 'license': 'AGPL-3.0', 'domain': 'learning-science', 'summary': 'Spaced-repetition flashcard system with scheduling algorithms.', 'extra_ops': ['srs_schedule', 'retention_estimate'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
}


def is_ankitects_anki_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ankitects_anki_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ankitects_anki_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ankitects_anki_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ankitects_anki_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ankitects_anki_available",
    "ankitects_anki_get_info",
    "ankitects_anki_memory_add",
    "ankitects_anki_memory_search",
    "ankitects_anki_run",
]
