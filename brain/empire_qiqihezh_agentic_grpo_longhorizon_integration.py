"""Agentic Grpo Longhorizon integration for OKTIMAS (9784/550) — post-training-rl.

Upstream : https://github.com/qiqihezh/agentic-grpo-longhorizon
License  : unverified
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: Fixing GRPO training collapse in long-horizon multi-tool agents. A lightweight PRM-Lite + LATA joint approach achieves +37% over vanilla GRPO on τ-bench airline (50-task, multi-turn).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9784, 'slug': 'qiqihezh/agentic-grpo-longhorizon', 'name': 'Agentic Grpo Longhorizon', 'license': 'unverified', 'domain': 'post-training-rl', 'summary': 'Fixing GRPO training collapse in long-horizon multi-tool agents. A lightweight PRM-Lite + LATA joint approach achieves +37% over vanilla GRPO on τ-bench airline (50-task, multi-turn).', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_qiqihezh_agentic_grpo_longhorizon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def qiqihezh_agentic_grpo_longhorizon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def qiqihezh_agentic_grpo_longhorizon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def qiqihezh_agentic_grpo_longhorizon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def qiqihezh_agentic_grpo_longhorizon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_qiqihezh_agentic_grpo_longhorizon_available",
    "qiqihezh_agentic_grpo_longhorizon_get_info",
    "qiqihezh_agentic_grpo_longhorizon_memory_add",
    "qiqihezh_agentic_grpo_longhorizon_memory_search",
    "qiqihezh_agentic_grpo_longhorizon_run",
]
