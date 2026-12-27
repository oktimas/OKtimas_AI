"""deck.gl integration for OKTIMAS (3227/550) — ui-visual.

Upstream : https://github.com/visgl/deck.gl
License  : MIT
Tier     : native-offline
Ops      : demo | visual_plan | snapshot_policy | visual_diff_check

What OKTIMAS does with it: deck.gl WebGL layers for large geospatial and data visualisation

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3227, 'slug': 'visgl/deck.gl', 'name': 'deck.gl', 'license': 'MIT', 'domain': 'ui-visual', 'summary': 'deck.gl WebGL layers for large geospatial and data visualisation', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_visgl_deck_gl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def visgl_deck_gl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def visgl_deck_gl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def visgl_deck_gl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def visgl_deck_gl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_visgl_deck_gl_available",
    "visgl_deck_gl_get_info",
    "visgl_deck_gl_memory_add",
    "visgl_deck_gl_memory_search",
    "visgl_deck_gl_run",
]
