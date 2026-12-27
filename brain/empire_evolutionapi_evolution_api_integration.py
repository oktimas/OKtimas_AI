"""evolution-api integration for OKTIMAS (7863/550) — messaging.

Upstream : https://github.com/EvolutionAPI/evolution-api
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | topology_plan | delivery_plan

What OKTIMAS does with it: Evolution-api (EvolutionAPI) — topology plans and delivery plans.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7863, 'slug': 'EvolutionAPI/evolution-api', 'name': 'evolution-api', 'license': 'Apache-2.0', 'domain': 'messaging', 'summary': 'Evolution-api (EvolutionAPI) — topology plans and delivery plans.', 'link_status': 'metadata-only', 'license_verified': True, 'license_detail': 'Apache-2.0 (metadata from LICENSE)'}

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


def is_evolutionapi_evolution_api_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def evolutionapi_evolution_api_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def evolutionapi_evolution_api_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def evolutionapi_evolution_api_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def evolutionapi_evolution_api_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_evolutionapi_evolution_api_available",
    "evolutionapi_evolution_api_get_info",
    "evolutionapi_evolution_api_memory_add",
    "evolutionapi_evolution_api_memory_search",
    "evolutionapi_evolution_api_run",
]
