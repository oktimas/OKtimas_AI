"""mpfb2 integration for OKTIMAS (6652/550) — 3d-cad.

Upstream : https://github.com/makehumancommunity/mpfb2
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | mesh_plan | cad_format_check | cad_export_plan

What OKTIMAS does with it: mpfb2 (makehumancommunity) — scene/addon plan, geometry check and render budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6652, 'slug': 'makehumancommunity/mpfb2', 'name': 'mpfb2', 'license': 'CC0-1.0', 'domain': '3d-cad', 'summary': 'mpfb2 (makehumancommunity) — scene/addon plan, geometry check and render budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC0-1.0 (read from LICENSE.md)'}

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


def is_makehumancommunity_mpfb2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def makehumancommunity_mpfb2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def makehumancommunity_mpfb2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def makehumancommunity_mpfb2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def makehumancommunity_mpfb2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_makehumancommunity_mpfb2_available",
    "makehumancommunity_mpfb2_get_info",
    "makehumancommunity_mpfb2_memory_add",
    "makehumancommunity_mpfb2_memory_search",
    "makehumancommunity_mpfb2_run",
]
