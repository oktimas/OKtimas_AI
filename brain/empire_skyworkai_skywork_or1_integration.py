"""Skywork-OR1 integration for OKTIMAS (91/550) — post-training-rl.

Upstream : https://github.com/SkyworkAI/Skywork-OR1
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rl_recipe | difficulty_filter | curriculum | config_review | train_plan | loss | dataset_audit

What OKTIMAS does with it: Skywork-OR1 (SkyworkAI) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 91, 'slug': 'SkyworkAI/Skywork-OR1', 'name': 'Skywork-OR1', 'license': 'Apache-2.0', 'domain': 'post-training-rl', 'summary': 'Skywork-OR1 (SkyworkAI) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['rl_recipe', 'difficulty_filter', 'curriculum'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_skyworkai_skywork_or1_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def skyworkai_skywork_or1_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def skyworkai_skywork_or1_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def skyworkai_skywork_or1_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def skyworkai_skywork_or1_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_skyworkai_skywork_or1_available",
    "skyworkai_skywork_or1_get_info",
    "skyworkai_skywork_or1_memory_add",
    "skyworkai_skywork_or1_memory_search",
    "skyworkai_skywork_or1_run",
]
