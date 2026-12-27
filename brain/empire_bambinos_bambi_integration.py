"""bambi integration for OKTIMAS (2914/550) — sensitivity-uq.

Upstream : https://github.com/bambinos/bambi
License  : MIT
Tier     : native-offline
Ops      : demo | sobol_index | sample_plan | surrogate_plan

What OKTIMAS does with it: bambi Bayesian mixed-effects models.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2914, 'slug': 'bambinos/bambi', 'name': 'bambi', 'license': 'MIT', 'domain': 'sensitivity-uq', 'summary': 'bambi Bayesian mixed-effects models.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_bambinos_bambi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bambinos_bambi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bambinos_bambi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bambinos_bambi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bambinos_bambi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_bambinos_bambi_available",
    "bambinos_bambi_get_info",
    "bambinos_bambi_memory_add",
    "bambinos_bambi_memory_search",
    "bambinos_bambi_run",
]
