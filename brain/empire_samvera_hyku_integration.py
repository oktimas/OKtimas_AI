"""Hyku integration for OKTIMAS (2532/550) — scholarly-publishing.

Upstream : https://github.com/samvera/hyku
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | doi_normalize | citation_parse | metadata_check

What OKTIMAS does with it: Repository application for digital collections.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2532, 'slug': 'samvera/hyku', 'name': 'Hyku', 'license': 'NOASSERTION', 'domain': 'scholarly-publishing', 'summary': 'Repository application for digital collections.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: Other'}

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


def is_samvera_hyku_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def samvera_hyku_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def samvera_hyku_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def samvera_hyku_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def samvera_hyku_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_samvera_hyku_available",
    "samvera_hyku_get_info",
    "samvera_hyku_memory_add",
    "samvera_hyku_memory_search",
    "samvera_hyku_run",
]
