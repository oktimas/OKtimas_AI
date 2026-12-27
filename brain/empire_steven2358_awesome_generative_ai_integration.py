"""awesome generative ai integration for OKTIMAS (2653/550) — catalog-registry.

Upstream : https://github.com/steven2358/awesome-generative-ai
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | catalog_search | catalog_entry | catalog_audit

What OKTIMAS does with it: Curated generative-AI projects, models, tools and demos.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2653, 'slug': 'steven2358/awesome-generative-ai', 'name': 'awesome generative ai', 'license': 'CC0-1.0', 'domain': 'catalog-registry', 'summary': 'Curated generative-AI projects, models, tools and demos.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC0-1.0 (read from LICENSE)'}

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


def is_steven2358_awesome_generative_ai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def steven2358_awesome_generative_ai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def steven2358_awesome_generative_ai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def steven2358_awesome_generative_ai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def steven2358_awesome_generative_ai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_steven2358_awesome_generative_ai_available",
    "steven2358_awesome_generative_ai_get_info",
    "steven2358_awesome_generative_ai_memory_add",
    "steven2358_awesome_generative_ai_memory_search",
    "steven2358_awesome_generative_ai_run",
]
