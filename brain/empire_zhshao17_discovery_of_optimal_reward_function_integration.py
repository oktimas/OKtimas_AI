"""Discovery Of Optimal Reward Function integration for OKTIMAS (6515/550) — rl-environment.

Upstream : https://github.com/zhshao17/Discovery-of-Optimal-Reward-function
License  : unverified
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Official implementation of the paper "Discovery of the Reward Function for Embodied RL Agents".

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6515, 'slug': 'zhshao17/Discovery-of-Optimal-Reward-function', 'name': 'Discovery Of Optimal Reward Function', 'license': 'unverified', 'domain': 'rl-environment', 'summary': 'Official implementation of the paper "Discovery of the Reward Function for Embodied RL Agents".', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_zhshao17_discovery_of_optimal_reward_function_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zhshao17_discovery_of_optimal_reward_function_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zhshao17_discovery_of_optimal_reward_function_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zhshao17_discovery_of_optimal_reward_function_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zhshao17_discovery_of_optimal_reward_function_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zhshao17_discovery_of_optimal_reward_function_available",
    "zhshao17_discovery_of_optimal_reward_function_get_info",
    "zhshao17_discovery_of_optimal_reward_function_memory_add",
    "zhshao17_discovery_of_optimal_reward_function_memory_search",
    "zhshao17_discovery_of_optimal_reward_function_run",
]
