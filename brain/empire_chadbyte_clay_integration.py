"""Clay integration for OKTIMAS (3761/550) — agent-architecture.

Upstream : https://github.com/chadbyte/clay
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: A self-hosted workspace where people and coding agents work together across projects, sessions, and providers.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3761, 'slug': 'chadbyte/clay', 'name': 'Clay', 'license': 'AGPL-3.0', 'domain': 'agent-architecture', 'summary': 'A self-hosted workspace where people and coding agents work together across projects, sessions, and providers.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_chadbyte_clay_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chadbyte_clay_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chadbyte_clay_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chadbyte_clay_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chadbyte_clay_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chadbyte_clay_available",
    "chadbyte_clay_get_info",
    "chadbyte_clay_memory_add",
    "chadbyte_clay_memory_search",
    "chadbyte_clay_run",
]
