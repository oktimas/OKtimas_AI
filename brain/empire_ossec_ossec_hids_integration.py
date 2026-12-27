"""ossec-hids integration for OKTIMAS (5406/550) — dfir-forensics.

Upstream : https://github.com/ossec/ossec-hids
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | timeline_merge | artifact_triage | hash_manifest

What OKTIMAS does with it: Ossec Hids (ossec) — forensic acquisition plans, IOC extraction and finding triage.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5406, 'slug': 'ossec/ossec-hids', 'name': 'ossec-hids', 'license': 'GPL-2.0', 'domain': 'dfir-forensics', 'summary': 'Ossec Hids (ossec) — forensic acquisition plans, IOC extraction and finding triage.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_ossec_ossec_hids_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ossec_ossec_hids_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ossec_ossec_hids_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ossec_ossec_hids_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ossec_ossec_hids_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ossec_ossec_hids_available",
    "ossec_ossec_hids_get_info",
    "ossec_ossec_hids_memory_add",
    "ossec_ossec_hids_memory_search",
    "ossec_ossec_hids_run",
]
