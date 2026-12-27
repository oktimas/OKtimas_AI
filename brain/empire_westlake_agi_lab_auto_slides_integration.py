"""Auto Slides integration for OKTIMAS (12209/550) — agent-society.

Upstream : https://github.com/Westlake-AGI-Lab/Auto-Slides
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: [ICME 2026] Official implementation of Auto-Slides: An Interactive Multi-Agent System for Creating and Customizing Research Presentations.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12209, 'slug': 'Westlake-AGI-Lab/Auto-Slides', 'name': 'Auto Slides', 'license': 'NOASSERTION', 'domain': 'agent-society', 'summary': '[ICME 2026] Official implementation of Auto-Slides: An Interactive Multi-Agent System for Creating and Customizing Research Presentations.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_westlake_agi_lab_auto_slides_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def westlake_agi_lab_auto_slides_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def westlake_agi_lab_auto_slides_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def westlake_agi_lab_auto_slides_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def westlake_agi_lab_auto_slides_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_westlake_agi_lab_auto_slides_available",
    "westlake_agi_lab_auto_slides_get_info",
    "westlake_agi_lab_auto_slides_memory_add",
    "westlake_agi_lab_auto_slides_memory_search",
    "westlake_agi_lab_auto_slides_run",
]
