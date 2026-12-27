"""memU integration for OKTIMAS (6195/550) — memory.

Upstream : https://github.com/NevaMind-AI/memU
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: memU (NevaMind-AI) — memory ranking, chunking, temporal decay and context compression.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6195, 'slug': 'NevaMind-AI/memU', 'name': 'memU', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': 'memU (NevaMind-AI) — memory ranking, chunking, temporal decay and context compression.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_nevamind_ai_memu_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nevamind_ai_memu_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nevamind_ai_memu_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nevamind_ai_memu_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nevamind_ai_memu_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nevamind_ai_memu_available",
    "nevamind_ai_memu_get_info",
    "nevamind_ai_memu_memory_add",
    "nevamind_ai_memu_memory_search",
    "nevamind_ai_memu_run",
]
