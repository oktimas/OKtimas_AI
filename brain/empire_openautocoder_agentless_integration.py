"""Agentless integration for OKTIMAS (1215/550) — agent-harness.

Upstream : https://github.com/OpenAutoCoder/Agentless
License  : MIT
Tier     : native-offline
Ops      : demo | patch_plan | repo_map | context_budget_plan | agent_cost_plan

What OKTIMAS does with it: Deliberately simple software-engineering agent: localise, repair and validate in fixed phases instead of an open agent loop.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1215, 'slug': 'OpenAutoCoder/Agentless', 'name': 'Agentless', 'license': 'MIT', 'domain': 'agent-harness', 'summary': 'Deliberately simple software-engineering agent: localise, repair and validate in fixed phases instead of an open agent loop.', 'extra_ops': ['patch_plan', 'repo_map'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_openautocoder_agentless_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openautocoder_agentless_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openautocoder_agentless_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openautocoder_agentless_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openautocoder_agentless_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openautocoder_agentless_available",
    "openautocoder_agentless_get_info",
    "openautocoder_agentless_memory_add",
    "openautocoder_agentless_memory_search",
    "openautocoder_agentless_run",
]
