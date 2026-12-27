"""gravitational/demo-teleport integration for OKTIMAS (6995/550) — identity-access.

Upstream : https://github.com/gravitational/teleport
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | sso_plan | rbac_check | token_audit

What OKTIMAS does with it: Demo Teleport (gravitational) — authn/authz plans, policy checks and session budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6995, 'slug': 'gravitational/teleport', 'name': 'gravitational/demo-teleport', 'license': 'AGPL-3.0', 'domain': 'identity-access', 'summary': 'Demo Teleport (gravitational) — authn/authz plans, policy checks and session budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_gravitational_teleport_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gravitational_teleport_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gravitational_teleport_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gravitational_teleport_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gravitational_teleport_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gravitational_teleport_available",
    "gravitational_teleport_get_info",
    "gravitational_teleport_memory_add",
    "gravitational_teleport_memory_search",
    "gravitational_teleport_run",
]
