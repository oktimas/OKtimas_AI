"""understand-r1-zero integration for OKTIMAS (97/550) — post-training-rl.

Upstream : https://github.com/sail-sg/understand-r1-zero
License  : MIT
Tier     : native-offline
Ops      : demo | rl_recipe | difficulty_filter | report | config_review | train_plan | loss | dataset_audit

What OKTIMAS does with it: understand-r1-zero (sail-sg) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 97, 'slug': 'sail-sg/understand-r1-zero', 'name': 'understand-r1-zero', 'license': 'MIT', 'domain': 'post-training-rl', 'summary': 'understand-r1-zero (sail-sg) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['rl_recipe', 'difficulty_filter', 'report'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_sail_sg_understand_r1_zero_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sail_sg_understand_r1_zero_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sail_sg_understand_r1_zero_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sail_sg_understand_r1_zero_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sail_sg_understand_r1_zero_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sail_sg_understand_r1_zero_available",
    "sail_sg_understand_r1_zero_get_info",
    "sail_sg_understand_r1_zero_memory_add",
    "sail_sg_understand_r1_zero_memory_search",
    "sail_sg_understand_r1_zero_run",
]
