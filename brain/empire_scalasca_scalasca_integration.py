"""Scalasca integration for OKTIMAS (5151/550) — profiling.

Upstream : https://github.com/Scalasca/scalasca
License  : unverified
Tier     : native-offline
Ops      : demo | profile_plan | hotspot_report | roofline_check | trace_budget

What OKTIMAS does with it: Scalasca (Scalasca) — profiling plan, hotspot report, roofline and trace-budget estimation for HPC builds.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5151, 'slug': 'Scalasca/scalasca', 'name': 'Scalasca', 'license': 'unverified', 'domain': 'profiling', 'summary': 'Scalasca (Scalasca) — profiling plan, hotspot report, roofline and trace-budget estimation for HPC builds.', 'link_status': 'ok', 'canonical_url': 'https://github.com/OpenCMISS-Dependencies/scalasca', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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
"canonical_url": SPEC["canonical_url"],}


def is_scalasca_scalasca_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def scalasca_scalasca_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def scalasca_scalasca_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def scalasca_scalasca_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def scalasca_scalasca_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_scalasca_scalasca_available",
    "scalasca_scalasca_get_info",
    "scalasca_scalasca_memory_add",
    "scalasca_scalasca_memory_search",
    "scalasca_scalasca_run",
]
