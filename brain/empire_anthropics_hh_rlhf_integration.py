"""hh-rlhf integration for OKTIMAS (135/550) — post-training-rl.

Upstream : https://github.com/anthropics/hh-rlhf
License  : MIT
Tier     : native-offline
Ops      : demo | preference_audit | judge_calibrate | dataset_audit | config_review | train_plan | loss

What OKTIMAS does with it: hh-rlhf (anthropics) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 135, 'slug': 'anthropics/hh-rlhf', 'name': 'hh-rlhf', 'license': 'MIT', 'domain': 'post-training-rl', 'summary': 'hh-rlhf (anthropics) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['preference_audit', 'judge_calibrate', 'dataset_audit'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_anthropics_hh_rlhf_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def anthropics_hh_rlhf_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def anthropics_hh_rlhf_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def anthropics_hh_rlhf_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def anthropics_hh_rlhf_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_anthropics_hh_rlhf_available",
    "anthropics_hh_rlhf_get_info",
    "anthropics_hh_rlhf_memory_add",
    "anthropics_hh_rlhf_memory_search",
    "anthropics_hh_rlhf_run",
]
