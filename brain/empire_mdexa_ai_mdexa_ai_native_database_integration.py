"""Mdexa AI Native Database integration for OKTIMAS (6997/550) — data-synthesis.

Upstream : https://github.com/mdexa-ai/mdexa-ai-native-database
License  : MIT
Tier     : native-offline
Ops      : demo | dataset_audit | filter | synthesize | dedup

What OKTIMAS does with it: Mdexa, the biomedical database agents call directly: hosted, cleaned data with official codebook text, plus source-cited license and access records for datasets and open models.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6997, 'slug': 'mdexa-ai/mdexa-ai-native-database', 'name': 'Mdexa AI Native Database', 'license': 'MIT', 'domain': 'data-synthesis', 'summary': 'Mdexa, the biomedical database agents call directly: hosted, cleaned data with official codebook text, plus source-cited license and access records for datasets and open models.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_mdexa_ai_mdexa_ai_native_database_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mdexa_ai_mdexa_ai_native_database_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mdexa_ai_mdexa_ai_native_database_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mdexa_ai_mdexa_ai_native_database_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mdexa_ai_mdexa_ai_native_database_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mdexa_ai_mdexa_ai_native_database_available",
    "mdexa_ai_mdexa_ai_native_database_get_info",
    "mdexa_ai_mdexa_ai_native_database_memory_add",
    "mdexa_ai_mdexa_ai_native_database_memory_search",
    "mdexa_ai_mdexa_ai_native_database_run",
]
