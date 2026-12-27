"""Hands-on Modern RL integration for OKTIMAS (2720/550) — rl-library.

Upstream : https://github.com/walkinglabs/hands-on-modern-rl
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | study_plan | episode_stats | compare | gae | config_review

What OKTIMAS does with it: Hands-on curriculum from basic RL concepts to LLM alignment, RLVR and agentic systems.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2720, 'slug': 'walkinglabs/hands-on-modern-rl', 'name': 'Hands-on Modern RL', 'license': 'NOASSERTION', 'domain': 'rl-library', 'summary': 'Hands-on curriculum from basic RL concepts to LLM alignment, RLVR and agentic systems.', 'extra_ops': ['study_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_walkinglabs_hands_on_modern_rl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def walkinglabs_hands_on_modern_rl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def walkinglabs_hands_on_modern_rl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def walkinglabs_hands_on_modern_rl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def walkinglabs_hands_on_modern_rl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_walkinglabs_hands_on_modern_rl_available",
    "walkinglabs_hands_on_modern_rl_get_info",
    "walkinglabs_hands_on_modern_rl_memory_add",
    "walkinglabs_hands_on_modern_rl_memory_search",
    "walkinglabs_hands_on_modern_rl_run",
]
