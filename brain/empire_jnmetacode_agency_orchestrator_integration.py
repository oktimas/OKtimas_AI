"""agency-orchestrator integration for OKTIMAS (394/463) — multi-agent.

Upstream : https://github.com/jnMetaCode/agency-orchestrator
License  : Apache-2.0 (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: agency-orchestrator (jnMetaCode) — team plan, role/handoff check and token/step budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10149, 'slug': 'jnMetaCode/agency-orchestrator', 'name': 'agency-orchestrator', 'license': 'Apache-2.0', 'domain': 'multi-agent', 'summary': 'agency-orchestrator (jnMetaCode) — team plan, role/handoff check and token/step budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 394, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/jnMetaCode/agency-orchestrator'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_jnmetacode_agency_orchestrator_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jnmetacode_agency_orchestrator_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jnmetacode_agency_orchestrator_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jnmetacode_agency_orchestrator_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jnmetacode_agency_orchestrator_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jnmetacode_agency_orchestrator_available",
    "jnmetacode_agency_orchestrator_get_info",
    "jnmetacode_agency_orchestrator_memory_add",
    "jnmetacode_agency_orchestrator_memory_search",
    "jnmetacode_agency_orchestrator_run",
]
