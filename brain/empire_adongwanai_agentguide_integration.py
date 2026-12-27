"""AgentGuide integration for OKTIMAS (9372/550) — browser-automation.

Upstream : https://github.com/adongwanai/AgentGuide
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | automation_plan | stealth_check | session_budget

What OKTIMAS does with it: AgentGuide (adongwanai) — browser run plans, selector checks and run budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9372, 'slug': 'adongwanai/AgentGuide', 'name': 'AgentGuide', 'license': 'CC-BY-4.0', 'domain': 'browser-automation', 'summary': 'AgentGuide (adongwanai) — browser run plans, selector checks and run budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution 4.0 International'}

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


def is_adongwanai_agentguide_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def adongwanai_agentguide_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def adongwanai_agentguide_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def adongwanai_agentguide_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def adongwanai_agentguide_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_adongwanai_agentguide_available",
    "adongwanai_agentguide_get_info",
    "adongwanai_agentguide_memory_add",
    "adongwanai_agentguide_memory_search",
    "adongwanai_agentguide_run",
]
