"""OWASP WSTG integration for OKTIMAS (1627/550) — security-ops.

Upstream : https://github.com/OWASP/wstg
License  : unverified
Tier     : native-offline
Ops      : demo | engagement_plan | finding_triage | ioc_extract | detonation_plan | attack_map

What OKTIMAS does with it: Web security testing guide with concrete test procedures.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1627, 'slug': 'OWASP/wstg', 'name': 'OWASP WSTG', 'license': 'unverified', 'domain': 'security-ops', 'summary': 'Web security testing guide with concrete test procedures.', 'extra_ops': ['engagement_plan', 'finding_triage'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_owasp_wstg_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def owasp_wstg_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def owasp_wstg_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def owasp_wstg_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def owasp_wstg_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_owasp_wstg_available",
    "owasp_wstg_get_info",
    "owasp_wstg_memory_add",
    "owasp_wstg_memory_search",
    "owasp_wstg_run",
]
