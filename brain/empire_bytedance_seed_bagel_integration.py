"""Bagel integration for OKTIMAS (2725/550) — model-family.

Upstream : https://github.com/ByteDance-Seed/Bagel
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: BAGEL open unified multimodal model with mixture-of-experts transformers.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2725, 'slug': 'ByteDance-Seed/Bagel', 'name': 'Bagel', 'license': 'Apache-2.0', 'domain': 'model-family', 'summary': 'BAGEL open unified multimodal model with mixture-of-experts transformers.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_bytedance_seed_bagel_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bytedance_seed_bagel_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bytedance_seed_bagel_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bytedance_seed_bagel_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bytedance_seed_bagel_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_bytedance_seed_bagel_available",
    "bytedance_seed_bagel_get_info",
    "bytedance_seed_bagel_memory_add",
    "bytedance_seed_bagel_memory_search",
    "bytedance_seed_bagel_run",
]
