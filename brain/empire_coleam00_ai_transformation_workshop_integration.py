"""AI Transformation Workshop integration for OKTIMAS (6990/550) — agent-architecture.

Upstream : https://github.com/coleam00/ai-transformation-workshop
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Workshop materials and demo app for 'Principles of Agentic Engineering' by Cole Medin — the AI layer concept, the PIV loop, and 15 reusable Claude Code commands you can drop into any project.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6990, 'slug': 'coleam00/ai-transformation-workshop', 'name': 'AI Transformation Workshop', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': "Workshop materials and demo app for 'Principles of Agentic Engineering' by Cole Medin — the AI layer concept, the PIV loop, and 15 reusable Claude Code commands you can drop into any project.", 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_coleam00_ai_transformation_workshop_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def coleam00_ai_transformation_workshop_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def coleam00_ai_transformation_workshop_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def coleam00_ai_transformation_workshop_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def coleam00_ai_transformation_workshop_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_coleam00_ai_transformation_workshop_available",
    "coleam00_ai_transformation_workshop_get_info",
    "coleam00_ai_transformation_workshop_memory_add",
    "coleam00_ai_transformation_workshop_memory_search",
    "coleam00_ai_transformation_workshop_run",
]
