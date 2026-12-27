"""owlapi integration for OKTIMAS (7712/550) — knowledge-ontology.

Upstream : https://github.com/owlcs/owlapi
License  : unverified
Tier     : native-offline
Ops      : demo | ontology_check | concept_relate | schema_map

What OKTIMAS does with it: Owlapi (owlcs) — ontology checks, concept relations and schema maps.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7712, 'slug': 'owlcs/owlapi', 'name': 'owlapi', 'license': 'unverified', 'domain': 'knowledge-ontology', 'summary': 'Owlapi (owlcs) — ontology checks, concept relations and schema maps.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no licence file found; repo reachable (pom.xml)'}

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


def is_owlcs_owlapi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def owlcs_owlapi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def owlcs_owlapi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def owlcs_owlapi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def owlcs_owlapi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_owlcs_owlapi_available",
    "owlcs_owlapi_get_info",
    "owlcs_owlapi_memory_add",
    "owlcs_owlapi_memory_search",
    "owlcs_owlapi_run",
]
