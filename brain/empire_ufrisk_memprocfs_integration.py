"""ufrisk/MemProcFS integration for OKTIMAS (9063/550) — dfir-forensics.

Upstream : https://github.com/ufrisk/MemProcFS
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | timeline_merge | artifact_triage | hash_manifest

What OKTIMAS does with it: MemProcFS (ufrisk) — triage plans, artifact checks and hashing manifests.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9063, 'slug': 'ufrisk/MemProcFS', 'name': 'ufrisk/MemProcFS', 'license': 'AGPL-3.0', 'domain': 'dfir-forensics', 'summary': 'MemProcFS (ufrisk) — triage plans, artifact checks and hashing manifests.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_ufrisk_memprocfs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ufrisk_memprocfs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ufrisk_memprocfs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ufrisk_memprocfs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ufrisk_memprocfs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ufrisk_memprocfs_available",
    "ufrisk_memprocfs_get_info",
    "ufrisk_memprocfs_memory_add",
    "ufrisk_memprocfs_memory_search",
    "ufrisk_memprocfs_run",
]
