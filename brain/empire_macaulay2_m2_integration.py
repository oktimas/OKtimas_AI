"""M2 integration for OKTIMAS (3811/550) — math-symbolic.

Upstream : https://github.com/Macaulay2/M2
License  : unverified
Tier     : native-offline
Ops      : demo | units_check | symbolic_solve | precision_plan

What OKTIMAS does with it: M2 (Macaulay2) — symbolic solving, unit checks and precision planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3811, 'slug': 'Macaulay2/M2', 'name': 'M2', 'license': 'unverified', 'domain': 'math-symbolic', 'summary': 'M2 (Macaulay2) — symbolic solving, unit checks and precision planning.', 'link_status': 'unknown', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_macaulay2_m2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def macaulay2_m2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def macaulay2_m2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def macaulay2_m2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def macaulay2_m2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_macaulay2_m2_available",
    "macaulay2_m2_get_info",
    "macaulay2_m2_memory_add",
    "macaulay2_m2_memory_search",
    "macaulay2_m2_run",
]
