"""openLCA integration for OKTIMAS (1615/550) — carbon-sustainability.

Upstream : https://github.com/GreenDelta/olca-app
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | lca_plan | carbon_estimate | energy_budget

What OKTIMAS does with it: Desktop LCA tool for building and running product models.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1615, 'slug': 'GreenDelta/olca-app', 'name': 'openLCA', 'license': 'MPL-2.0', 'domain': 'carbon-sustainability', 'summary': 'Desktop LCA tool for building and running product models.', 'extra_ops': ['lca_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MPL-2.0 (read from LICENSE.txt)'}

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


def is_greendelta_olca_app_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def greendelta_olca_app_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def greendelta_olca_app_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def greendelta_olca_app_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def greendelta_olca_app_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_greendelta_olca_app_available",
    "greendelta_olca_app_get_info",
    "greendelta_olca_app_memory_add",
    "greendelta_olca_app_memory_search",
    "greendelta_olca_app_run",
]
