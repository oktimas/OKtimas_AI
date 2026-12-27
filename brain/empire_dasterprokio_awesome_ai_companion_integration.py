"""Awesome AI Companion integration for OKTIMAS (3482/550) — memory.

Upstream : https://github.com/DasterProkio/awesome-ai-companion
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Open-source AI companions, desktop pets, long-term memory & proactive chat. 人机恋开源项目大全。让你的家机能够脱离官端自主存在，拥有记忆和主动性。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3482, 'slug': 'DasterProkio/awesome-ai-companion', 'name': 'Awesome AI Companion', 'license': 'CC-BY-4.0', 'domain': 'memory', 'summary': 'Open-source AI companions, desktop pets, long-term memory & proactive chat. 人机恋开源项目大全。让你的家机能够脱离官端自主存在，拥有记忆和主动性。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution 4.0 International'}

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


def is_dasterprokio_awesome_ai_companion_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dasterprokio_awesome_ai_companion_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dasterprokio_awesome_ai_companion_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dasterprokio_awesome_ai_companion_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dasterprokio_awesome_ai_companion_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dasterprokio_awesome_ai_companion_available",
    "dasterprokio_awesome_ai_companion_get_info",
    "dasterprokio_awesome_ai_companion_memory_add",
    "dasterprokio_awesome_ai_companion_memory_search",
    "dasterprokio_awesome_ai_companion_run",
]
