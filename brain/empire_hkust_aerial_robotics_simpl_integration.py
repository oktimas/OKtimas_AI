"""SIMPL integration for OKTIMAS (10055/550) — rl-environment.

Upstream : https://github.com/HKUST-Aerial-Robotics/SIMPL
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: SIMPL: A Simple and Efficient Multi-agent Motion Prediction Baseline for Autonomous Driving.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10055, 'slug': 'HKUST-Aerial-Robotics/SIMPL', 'name': 'SIMPL', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'SIMPL: A Simple and Efficient Multi-agent Motion Prediction Baseline for Autonomous Driving.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_hkust_aerial_robotics_simpl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hkust_aerial_robotics_simpl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hkust_aerial_robotics_simpl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hkust_aerial_robotics_simpl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hkust_aerial_robotics_simpl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hkust_aerial_robotics_simpl_available",
    "hkust_aerial_robotics_simpl_get_info",
    "hkust_aerial_robotics_simpl_memory_add",
    "hkust_aerial_robotics_simpl_memory_search",
    "hkust_aerial_robotics_simpl_run",
]
