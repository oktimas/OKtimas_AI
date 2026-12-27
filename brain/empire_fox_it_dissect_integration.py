"""Dissect integration for OKTIMAS (1868/550) — dfir-forensics.

Upstream : https://github.com/fox-it/dissect
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | timeline_merge | artifact_triage | hash_manifest

What OKTIMAS does with it: Forensic framework for parsing disk and memory artefacts.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1868, 'slug': 'fox-it/dissect', 'name': 'Dissect', 'license': 'AGPL-3.0', 'domain': 'dfir-forensics', 'summary': 'Forensic framework for parsing disk and memory artefacts.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_fox_it_dissect_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fox_it_dissect_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fox_it_dissect_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fox_it_dissect_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fox_it_dissect_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fox_it_dissect_available",
    "fox_it_dissect_get_info",
    "fox_it_dissect_memory_add",
    "fox_it_dissect_memory_search",
    "fox_it_dissect_run",
]
