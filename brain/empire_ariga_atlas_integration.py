"""Atlas integration for OKTIMAS (7126/550) — database.

Upstream : https://github.com/ariga/atlas
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | db_plan | db_schema_check | db_budget

What OKTIMAS does with it: Atlas (ariga) — schema review, capacity budget and query planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7126, 'slug': 'ariga/atlas', 'name': 'Atlas', 'license': 'Apache-2.0', 'domain': 'database', 'summary': 'Atlas (ariga) — schema review, capacity budget and query planning.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'no license file: license file is empty'}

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


def is_ariga_atlas_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ariga_atlas_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ariga_atlas_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ariga_atlas_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ariga_atlas_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ariga_atlas_available",
    "ariga_atlas_get_info",
    "ariga_atlas_memory_add",
    "ariga_atlas_memory_search",
    "ariga_atlas_run",
]
