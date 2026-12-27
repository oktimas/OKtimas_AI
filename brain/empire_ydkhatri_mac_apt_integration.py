"""ydkhatri/mac_apt integration for OKTIMAS (9101/550) — dfir-forensics.

Upstream : https://github.com/ydkhatri/mac_apt
License  : MIT
Tier     : native-offline
Ops      : demo | timeline_merge | artifact_triage | hash_manifest

What OKTIMAS does with it: mac_apt (ydkhatri) — triage plans, artifact checks and hashing manifests.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9101, 'slug': 'ydkhatri/mac_apt', 'name': 'ydkhatri/mac_apt', 'license': 'MIT', 'domain': 'dfir-forensics', 'summary': 'mac_apt (ydkhatri) — triage plans, artifact checks and hashing manifests.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_ydkhatri_mac_apt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ydkhatri_mac_apt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ydkhatri_mac_apt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ydkhatri_mac_apt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ydkhatri_mac_apt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ydkhatri_mac_apt_available",
    "ydkhatri_mac_apt_get_info",
    "ydkhatri_mac_apt_memory_add",
    "ydkhatri_mac_apt_memory_search",
    "ydkhatri_mac_apt_run",
]
