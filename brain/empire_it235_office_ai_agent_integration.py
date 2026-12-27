"""Office AI Agent integration for OKTIMAS (9932/550) — agent-architecture.

Upstream : https://github.com/it235/office-ai-agent
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Office AI Native Plugin，Support Excel/Word/PPT/WPS（Office AI intelligent agent plugin based on Visual Studio+VSTO+VB.net (compatible with WPS).）.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9932, 'slug': 'it235/office-ai-agent', 'name': 'Office AI Agent', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': 'Office AI Native Plugin，Support Excel/Word/PPT/WPS（Office AI intelligent agent plugin based on Visual Studio+VSTO+VB.net (compatible with WPS).）.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_it235_office_ai_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def it235_office_ai_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def it235_office_ai_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def it235_office_ai_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def it235_office_ai_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_it235_office_ai_agent_available",
    "it235_office_ai_agent_get_info",
    "it235_office_ai_agent_memory_add",
    "it235_office_ai_agent_memory_search",
    "it235_office_ai_agent_run",
]
