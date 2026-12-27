"""SharPersist integration for OKTIMAS (7433/550) — dfir-forensics.

Upstream : https://github.com/mandiant/SharPersist
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | timeline_merge | artifact_triage | hash_manifest

What OKTIMAS does with it: SharPersist (mandiant) — timeline merge, artifact triage and hash manifests.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7433, 'slug': 'mandiant/SharPersist', 'name': 'SharPersist', 'license': 'Apache-2.0', 'domain': 'dfir-forensics', 'summary': 'SharPersist (mandiant) — timeline merge, artifact triage and hash manifests.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_mandiant_sharpersist_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mandiant_sharpersist_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mandiant_sharpersist_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mandiant_sharpersist_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mandiant_sharpersist_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mandiant_sharpersist_available",
    "mandiant_sharpersist_get_info",
    "mandiant_sharpersist_memory_add",
    "mandiant_sharpersist_memory_search",
    "mandiant_sharpersist_run",
]
