"""MAmmoTH integration for OKTIMAS (115/550) — rl-environment.

Upstream : https://github.com/TIGER-AI-Lab/MAmmoTH
License  : unverified
Tier     : native-offline
Ops      : demo | synthesize | program | dataset_audit | episode_stats | compare | rollout

What OKTIMAS does with it: MAmmoTH (TIGER-AI-Lab) — rl-environment integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 115, 'slug': 'TIGER-AI-Lab/MAmmoTH', 'name': 'MAmmoTH', 'license': 'unverified', 'domain': 'rl-environment', 'summary': 'MAmmoTH (TIGER-AI-Lab) — rl-environment integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['synthesize', 'program', 'dataset_audit'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_tiger_ai_lab_mammoth_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tiger_ai_lab_mammoth_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tiger_ai_lab_mammoth_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tiger_ai_lab_mammoth_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tiger_ai_lab_mammoth_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tiger_ai_lab_mammoth_available",
    "tiger_ai_lab_mammoth_get_info",
    "tiger_ai_lab_mammoth_memory_add",
    "tiger_ai_lab_mammoth_memory_search",
    "tiger_ai_lab_mammoth_run",
]
