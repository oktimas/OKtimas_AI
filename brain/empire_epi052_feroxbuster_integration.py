"""feroxbuster integration for OKTIMAS (916/550) — security-ops.

Upstream : https://github.com/epi052/feroxbuster
License  : MIT
Tier     : native-offline
Ops      : demo | engagement_plan | ioc_extract | finding_triage | detonation_plan | attack_map

What OKTIMAS does with it: Recursive content-discovery scanner.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 916, 'slug': 'epi052/feroxbuster', 'name': 'feroxbuster', 'license': 'MIT', 'domain': 'security-ops', 'summary': 'Recursive content-discovery scanner.', 'extra_ops': ['engagement_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_epi052_feroxbuster_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def epi052_feroxbuster_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def epi052_feroxbuster_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def epi052_feroxbuster_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def epi052_feroxbuster_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_epi052_feroxbuster_available",
    "epi052_feroxbuster_get_info",
    "epi052_feroxbuster_memory_add",
    "epi052_feroxbuster_memory_search",
    "epi052_feroxbuster_run",
]
