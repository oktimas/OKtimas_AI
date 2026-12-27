"""ssi integration for OKTIMAS (4503/550) — did-vc.

Upstream : https://github.com/spruceid/ssi
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | did_plan | credential_check | did_budget

What OKTIMAS does with it: ssi (spruceid) — identity plans, credential-schema checks and resolver budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4503, 'slug': 'spruceid/ssi', 'name': 'ssi', 'license': 'Apache-2.0', 'domain': 'did-vc', 'summary': 'ssi (spruceid) — identity plans, credential-schema checks and resolver budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_spruceid_ssi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def spruceid_ssi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def spruceid_ssi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def spruceid_ssi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def spruceid_ssi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_spruceid_ssi_available",
    "spruceid_ssi_get_info",
    "spruceid_ssi_memory_add",
    "spruceid_ssi_memory_search",
    "spruceid_ssi_run",
]
