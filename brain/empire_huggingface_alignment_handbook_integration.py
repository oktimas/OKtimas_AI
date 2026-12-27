"""alignment-handbook integration for OKTIMAS (82/550) — post-training-rl.

Upstream : https://github.com/huggingface/alignment-handbook
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | train_plan | curriculum | loss | config_review | dataset_audit

What OKTIMAS does with it: alignment recipes; OKTIMAS gets recipe selection.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 82, 'slug': 'huggingface/alignment-handbook', 'name': 'alignment-handbook', 'license': 'Apache-2.0', 'domain': 'post-training-rl', 'summary': 'alignment recipes; OKTIMAS gets recipe selection.', 'extra_ops': ['train_plan', 'curriculum', 'loss'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_huggingface_alignment_handbook_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def huggingface_alignment_handbook_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def huggingface_alignment_handbook_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def huggingface_alignment_handbook_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def huggingface_alignment_handbook_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_huggingface_alignment_handbook_available",
    "huggingface_alignment_handbook_get_info",
    "huggingface_alignment_handbook_memory_add",
    "huggingface_alignment_handbook_memory_search",
    "huggingface_alignment_handbook_run",
]
