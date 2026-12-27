"""Vision Agent integration for OKTIMAS (2685/550) — document-ai.

Upstream : https://github.com/landing-ai/vision-agent
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | extract_plan | parse_plan | layout_plan | table_plan | ocr_budget

What OKTIMAS does with it: Agentic document extraction with vision models (now deprecated in favour of ADE).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2685, 'slug': 'landing-ai/vision-agent', 'name': 'Vision Agent', 'license': 'Apache-2.0', 'domain': 'document-ai', 'summary': 'Agentic document extraction with vision models (now deprecated in favour of ADE).', 'extra_ops': ['extract_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_landing_ai_vision_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def landing_ai_vision_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def landing_ai_vision_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def landing_ai_vision_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def landing_ai_vision_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_landing_ai_vision_agent_available",
    "landing_ai_vision_agent_get_info",
    "landing_ai_vision_agent_memory_add",
    "landing_ai_vision_agent_memory_search",
    "landing_ai_vision_agent_run",
]
