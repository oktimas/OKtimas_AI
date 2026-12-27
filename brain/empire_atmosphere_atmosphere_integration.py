"""Atmosphere integration for OKTIMAS (2982/550) — jvm-ecosystem.

Upstream : https://github.com/Atmosphere/atmosphere
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | agent_spec | jvm_plan | jvm_config_check | jvm_heap_budget | jvm_feature_matrix

What OKTIMAS does with it: Portable AI agent runtime for the JVM: one agent class runs on Spring AI, LangChain4j and more.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2982, 'slug': 'Atmosphere/atmosphere', 'name': 'Atmosphere', 'license': 'Apache-2.0', 'domain': 'jvm-ecosystem', 'summary': 'Portable AI agent runtime for the JVM: one agent class runs on Spring AI, LangChain4j and more.', 'extra_ops': ['agent_spec'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_atmosphere_atmosphere_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def atmosphere_atmosphere_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def atmosphere_atmosphere_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def atmosphere_atmosphere_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def atmosphere_atmosphere_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_atmosphere_atmosphere_available",
    "atmosphere_atmosphere_get_info",
    "atmosphere_atmosphere_memory_add",
    "atmosphere_atmosphere_memory_search",
    "atmosphere_atmosphere_run",
]
