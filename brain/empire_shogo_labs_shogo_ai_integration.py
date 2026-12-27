"""Shogo AI integration for OKTIMAS (3877/550) — agent-architecture.

Upstream : https://github.com/shogo-labs/shogo-ai
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Open-source platform for building and running AI agents. TypeScript monorepo. SDK and client libraries MIT-licensed; server components AGPL-3.0.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3877, 'slug': 'shogo-labs/shogo-ai', 'name': 'Shogo AI', 'license': 'AGPL-3.0', 'domain': 'agent-architecture', 'summary': 'Open-source platform for building and running AI agents. TypeScript monorepo. SDK and client libraries MIT-licensed; server components AGPL-3.0.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_shogo_labs_shogo_ai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shogo_labs_shogo_ai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shogo_labs_shogo_ai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shogo_labs_shogo_ai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shogo_labs_shogo_ai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shogo_labs_shogo_ai_available",
    "shogo_labs_shogo_ai_get_info",
    "shogo_labs_shogo_ai_memory_add",
    "shogo_labs_shogo_ai_memory_search",
    "shogo_labs_shogo_ai_run",
]
