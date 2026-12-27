"""Mava integration for OKTIMAS (386/550) — rl-library.

Upstream : https://github.com/instadeepai/Mava
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | episode_stats | team_select | compare | gae | config_review

What OKTIMAS does with it: Mava (instadeepai) — rl-library integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 386, 'slug': 'instadeepai/Mava', 'name': 'Mava', 'license': 'Apache-2.0', 'domain': 'rl-library', 'summary': 'Mava (instadeepai) — rl-library integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['episode_stats', 'team_select'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_instadeepai_mava_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def instadeepai_mava_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def instadeepai_mava_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def instadeepai_mava_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def instadeepai_mava_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_instadeepai_mava_available",
    "instadeepai_mava_get_info",
    "instadeepai_mava_memory_add",
    "instadeepai_mava_memory_search",
    "instadeepai_mava_run",
]
