"""Drawio Scientific Illustrator integration for OKTIMAS (3349/550) — agent-architecture.

Upstream : https://github.com/icebird1998/drawio-scientific-illustrator
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Live MCP control of the visible draw.io canvas for step-by-step scientific illustration in Codex.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3349, 'slug': 'icebird1998/drawio-scientific-illustrator', 'name': 'Drawio Scientific Illustrator', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Live MCP control of the visible draw.io canvas for step-by-step scientific illustration in Codex.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_icebird1998_drawio_scientific_illustrator_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def icebird1998_drawio_scientific_illustrator_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def icebird1998_drawio_scientific_illustrator_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def icebird1998_drawio_scientific_illustrator_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def icebird1998_drawio_scientific_illustrator_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_icebird1998_drawio_scientific_illustrator_available",
    "icebird1998_drawio_scientific_illustrator_get_info",
    "icebird1998_drawio_scientific_illustrator_memory_add",
    "icebird1998_drawio_scientific_illustrator_memory_search",
    "icebird1998_drawio_scientific_illustrator_run",
]
