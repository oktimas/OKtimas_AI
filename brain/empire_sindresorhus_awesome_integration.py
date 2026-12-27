"""awesome integration for OKTIMAS (2644/550) — catalog-registry.

Upstream : https://github.com/sindresorhus/awesome
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | catalog_search | catalog_entry | catalog_audit

What OKTIMAS does with it: Meta-list of curated awesome lists covering every software domain.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2644, 'slug': 'sindresorhus/awesome', 'name': 'awesome', 'license': 'CC0-1.0', 'domain': 'catalog-registry', 'summary': 'Meta-list of curated awesome lists covering every software domain.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC0-1.0 (read from license)'}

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


def is_sindresorhus_awesome_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sindresorhus_awesome_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sindresorhus_awesome_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sindresorhus_awesome_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sindresorhus_awesome_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sindresorhus_awesome_available",
    "sindresorhus_awesome_get_info",
    "sindresorhus_awesome_memory_add",
    "sindresorhus_awesome_memory_search",
    "sindresorhus_awesome_run",
]
