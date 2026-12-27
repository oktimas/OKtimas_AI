"""Awesome AI Memory integration for OKTIMAS (5015/550) — memory.

Upstream : https://github.com/XiaomingX/awesome-ai-memory
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: A list of AI memory projects（ AI长期记忆的开源和商业项目列表）.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5015, 'slug': 'XiaomingX/awesome-ai-memory', 'name': 'Awesome AI Memory', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': 'A list of AI memory projects（ AI长期记忆的开源和商业项目列表）.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_xiaomingx_awesome_ai_memory_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xiaomingx_awesome_ai_memory_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xiaomingx_awesome_ai_memory_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xiaomingx_awesome_ai_memory_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xiaomingx_awesome_ai_memory_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xiaomingx_awesome_ai_memory_available",
    "xiaomingx_awesome_ai_memory_get_info",
    "xiaomingx_awesome_ai_memory_memory_add",
    "xiaomingx_awesome_ai_memory_memory_search",
    "xiaomingx_awesome_ai_memory_run",
]
