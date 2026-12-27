"""John the Ripper integration for OKTIMAS (919/550) — security-ops.

Upstream : https://github.com/openwall/john
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | detonation_plan | ioc_extract | engagement_plan | finding_triage | attack_map

What OKTIMAS does with it: Password cracker for auditing your own hashes offline.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 919, 'slug': 'openwall/john', 'name': 'John the Ripper', 'license': 'GPL-2.0', 'domain': 'security-ops', 'summary': 'Password cracker for auditing your own hashes offline.', 'extra_ops': ['detonation_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_openwall_john_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openwall_john_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openwall_john_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openwall_john_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openwall_john_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openwall_john_available",
    "openwall_john_get_info",
    "openwall_john_memory_add",
    "openwall_john_memory_search",
    "openwall_john_run",
]
