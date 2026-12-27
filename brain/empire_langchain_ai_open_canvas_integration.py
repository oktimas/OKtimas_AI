"""open-canvas integration for OKTIMAS (5733/550) — agent-sdk.

Upstream : https://github.com/langchain-ai/open-canvas
License  : MIT
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: Open-canvas (langchain-ai) — SDK/UI integration planning over the public agent API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5733, 'slug': 'langchain-ai/open-canvas', 'name': 'open-canvas', 'license': 'MIT', 'domain': 'agent-sdk', 'summary': 'Open-canvas (langchain-ai) — SDK/UI integration planning over the public agent API.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_langchain_ai_open_canvas_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def langchain_ai_open_canvas_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def langchain_ai_open_canvas_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def langchain_ai_open_canvas_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def langchain_ai_open_canvas_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_langchain_ai_open_canvas_available",
    "langchain_ai_open_canvas_get_info",
    "langchain_ai_open_canvas_memory_add",
    "langchain_ai_open_canvas_memory_search",
    "langchain_ai_open_canvas_run",
]
