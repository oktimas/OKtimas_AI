"""babyai integration for OKTIMAS (344/550) — rl-environment.

Upstream : https://github.com/mila-iqia/babyai
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | env_spec | episode_stats | compare | rollout

What OKTIMAS does with it: babyai (mila-iqia) — rl-environment integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 344, 'slug': 'mila-iqia/babyai', 'name': 'babyai', 'license': 'BSD-3-Clause', 'domain': 'rl-environment', 'summary': 'babyai (mila-iqia) — rl-environment integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['env_spec', 'episode_stats'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_mila_iqia_babyai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mila_iqia_babyai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mila_iqia_babyai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mila_iqia_babyai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mila_iqia_babyai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mila_iqia_babyai_available",
    "mila_iqia_babyai_get_info",
    "mila_iqia_babyai_memory_add",
    "mila_iqia_babyai_memory_search",
    "mila_iqia_babyai_run",
]
