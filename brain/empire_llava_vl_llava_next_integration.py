"""LLaVA NeXT integration for OKTIMAS (2720/550) — model-family.

Upstream : https://github.com/LLaVA-VL/LLaVA-NeXT
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: LLaVA-NeXT multimodal models with higher resolution and video support.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2720, 'slug': 'LLaVA-VL/LLaVA-NeXT', 'name': 'LLaVA NeXT', 'license': 'Apache-2.0', 'domain': 'model-family', 'summary': 'LLaVA-NeXT multimodal models with higher resolution and video support.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_llava_vl_llava_next_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def llava_vl_llava_next_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def llava_vl_llava_next_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def llava_vl_llava_next_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def llava_vl_llava_next_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_llava_vl_llava_next_available",
    "llava_vl_llava_next_get_info",
    "llava_vl_llava_next_memory_add",
    "llava_vl_llava_next_memory_search",
    "llava_vl_llava_next_run",
]
