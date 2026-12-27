"""Codeevolve integration for OKTIMAS (6534/550) — self-improvement.

Upstream : https://github.com/inter-science/codeevolve
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | islands | mutations | fitness_gate | score | compress

What OKTIMAS does with it: CodeEvolve is an open-source evolutionary coding agent for algorithm discovery and optimization.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6534, 'slug': 'inter-science/codeevolve', 'name': 'Codeevolve', 'license': 'Apache-2.0', 'domain': 'self-improvement', 'summary': 'CodeEvolve is an open-source evolutionary coding agent for algorithm discovery and optimization.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_inter_science_codeevolve_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def inter_science_codeevolve_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def inter_science_codeevolve_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def inter_science_codeevolve_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def inter_science_codeevolve_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_inter_science_codeevolve_available",
    "inter_science_codeevolve_get_info",
    "inter_science_codeevolve_memory_add",
    "inter_science_codeevolve_memory_search",
    "inter_science_codeevolve_run",
]
