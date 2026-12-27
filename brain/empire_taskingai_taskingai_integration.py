"""TaskingAI/TaskingAI integration for OKTIMAS (6859/550) — agent-architecture.

Upstream : https://github.com/TaskingAI/TaskingAI
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Taskingai (TaskingAI) — multi-agent orchestration plans, tool-permission checks and token/cost budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6859, 'slug': 'TaskingAI/TaskingAI', 'name': 'TaskingAI/TaskingAI', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': 'Taskingai (TaskingAI) — multi-agent orchestration plans, tool-permission checks and token/cost budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_taskingai_taskingai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def taskingai_taskingai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def taskingai_taskingai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def taskingai_taskingai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def taskingai_taskingai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_taskingai_taskingai_available",
    "taskingai_taskingai_get_info",
    "taskingai_taskingai_memory_add",
    "taskingai_taskingai_memory_search",
    "taskingai_taskingai_run",
]
