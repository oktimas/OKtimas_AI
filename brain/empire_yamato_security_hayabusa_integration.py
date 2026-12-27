"""Hayabusa integration for OKTIMAS (1633/550) — dfir-forensics.

Upstream : https://github.com/Yamato-Security/hayabusa
License  : unverified
Tier     : native-offline
Ops      : demo | ioc_extract | detonation_plan | timeline_merge | artifact_triage | hash_manifest

What OKTIMAS does with it: Windows event log threat hunting and fast forensics tool.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1633, 'slug': 'Yamato-Security/hayabusa', 'name': 'Hayabusa', 'license': 'unverified', 'domain': 'dfir-forensics', 'summary': 'Windows event log threat hunting and fast forensics tool.', 'extra_ops': ['ioc_extract', 'detonation_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_yamato_security_hayabusa_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yamato_security_hayabusa_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yamato_security_hayabusa_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yamato_security_hayabusa_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yamato_security_hayabusa_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yamato_security_hayabusa_available",
    "yamato_security_hayabusa_get_info",
    "yamato_security_hayabusa_memory_add",
    "yamato_security_hayabusa_memory_search",
    "yamato_security_hayabusa_run",
]
