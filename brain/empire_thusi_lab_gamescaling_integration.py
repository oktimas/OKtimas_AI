"""GameScaling integration for OKTIMAS (4035/550) — rl-environment.

Upstream : https://github.com/THUSI-Lab/GameScaling
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: [ICLR 2027] Scaling in Games: Continued Pre-Training for Embodied Agents in Diverse Virtual Worlds. Weights on Hugging Face.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4035, 'slug': 'THUSI-Lab/GameScaling', 'name': 'GameScaling', 'license': 'Apache-2.0', 'domain': 'rl-environment', 'summary': '[ICLR 2027] Scaling in Games: Continued Pre-Training for Embodied Agents in Diverse Virtual Worlds. Weights on Hugging Face.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_thusi_lab_gamescaling_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def thusi_lab_gamescaling_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def thusi_lab_gamescaling_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def thusi_lab_gamescaling_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def thusi_lab_gamescaling_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_thusi_lab_gamescaling_available",
    "thusi_lab_gamescaling_get_info",
    "thusi_lab_gamescaling_memory_add",
    "thusi_lab_gamescaling_memory_search",
    "thusi_lab_gamescaling_run",
]
