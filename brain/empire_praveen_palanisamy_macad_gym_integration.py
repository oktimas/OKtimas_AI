"""Macad Gym integration for OKTIMAS (11249/550) — rl-environment.

Upstream : https://github.com/praveen-palanisamy/macad-gym
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Multi-Agent Connected Autonomous Driving (MACAD) Gym environments for Deep RL. Code for the paper presented in the Machine Learning for Autonomous Driving Workshop at NeurIPS 2019:.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11249, 'slug': 'praveen-palanisamy/macad-gym', 'name': 'Macad Gym', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'Multi-Agent Connected Autonomous Driving (MACAD) Gym environments for Deep RL. Code for the paper presented in the Machine Learning for Autonomous Driving Workshop at NeurIPS 2019:.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_praveen_palanisamy_macad_gym_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def praveen_palanisamy_macad_gym_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def praveen_palanisamy_macad_gym_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def praveen_palanisamy_macad_gym_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def praveen_palanisamy_macad_gym_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_praveen_palanisamy_macad_gym_available",
    "praveen_palanisamy_macad_gym_get_info",
    "praveen_palanisamy_macad_gym_memory_add",
    "praveen_palanisamy_macad_gym_memory_search",
    "praveen_palanisamy_macad_gym_run",
]
