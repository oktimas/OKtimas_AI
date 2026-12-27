"""Awesome-LLM-Post-training integration for OKTIMAS (63/550) — post-training-rl.

Upstream : https://github.com/mbzuai-oryx/Awesome-LLM-Post-training
License  : unverified
Tier     : native-offline
Ops      : demo | template | compress | vote | config_review | train_plan | loss | dataset_audit

What OKTIMAS does with it: post-training survey index; OKTIMAS gets a post-training technique index.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 63, 'slug': 'mbzuai-oryx/Awesome-LLM-Post-training', 'name': 'Awesome-LLM-Post-training', 'license': 'unverified', 'domain': 'post-training-rl', 'summary': 'post-training survey index; OKTIMAS gets a post-training technique index.', 'extra_ops': ['template', 'compress', 'vote'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_mbzuai_oryx_awesome_llm_post_training_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mbzuai_oryx_awesome_llm_post_training_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mbzuai_oryx_awesome_llm_post_training_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mbzuai_oryx_awesome_llm_post_training_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mbzuai_oryx_awesome_llm_post_training_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mbzuai_oryx_awesome_llm_post_training_available",
    "mbzuai_oryx_awesome_llm_post_training_get_info",
    "mbzuai_oryx_awesome_llm_post_training_memory_add",
    "mbzuai_oryx_awesome_llm_post_training_memory_search",
    "mbzuai_oryx_awesome_llm_post_training_run",
]
