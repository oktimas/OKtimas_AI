"""prm800k integration for OKTIMAS (111/550) — benchmark.

Upstream : https://github.com/openai/prm800k
License  : MIT
Tier     : native-offline
Ops      : demo | reward_score | report | grade | needle | normalize

What OKTIMAS does with it: prm800k (openai) — benchmark integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 111, 'slug': 'openai/prm800k', 'name': 'prm800k', 'license': 'MIT', 'domain': 'benchmark', 'summary': 'prm800k (openai) — benchmark integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['reward_score', 'report'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_openai_prm800k_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openai_prm800k_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openai_prm800k_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openai_prm800k_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openai_prm800k_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openai_prm800k_available",
    "openai_prm800k_get_info",
    "openai_prm800k_memory_add",
    "openai_prm800k_memory_search",
    "openai_prm800k_run",
]
