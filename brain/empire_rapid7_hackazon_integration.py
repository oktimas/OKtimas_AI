"""rapid7/hackazon integration for OKTIMAS (9134/550) — vuln-lab.

Upstream : https://github.com/rapid7/hackazon
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | lab_deploy_plan | lab_target_check | lab_budget | lab_matrix

What OKTIMAS does with it: hackazon (rapid7) — lab deployment plans, target safety checks and lab budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9134, 'slug': 'rapid7/hackazon', 'name': 'rapid7/hackazon', 'license': 'Apache-2.0', 'domain': 'vuln-lab', 'summary': 'hackazon (rapid7) — lab deployment plans, target safety checks and lab budgets.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_rapid7_hackazon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rapid7_hackazon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rapid7_hackazon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rapid7_hackazon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rapid7_hackazon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rapid7_hackazon_available",
    "rapid7_hackazon_get_info",
    "rapid7_hackazon_memory_add",
    "rapid7_hackazon_memory_search",
    "rapid7_hackazon_run",
]
