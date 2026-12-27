"""Q36 integration for OKTIMAS (5875/550) — model-family.

Upstream : https://github.com/Ninnix/q36
License  : MIT
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: Qwen4-35B-A3B, Qwen3.8-27B, Muse Glimmer 1.5 and Inkling Mini 2 local inference engine for AMD BC-250 (Vulkan).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5875, 'slug': 'Ninnix/q36', 'name': 'Q36', 'license': 'MIT', 'domain': 'model-family', 'summary': 'Qwen4-35B-A3B, Qwen3.8-27B, Muse Glimmer 1.5 and Inkling Mini 2 local inference engine for AMD BC-250 (Vulkan).', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ninnix_q36_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ninnix_q36_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ninnix_q36_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ninnix_q36_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ninnix_q36_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ninnix_q36_available",
    "ninnix_q36_get_info",
    "ninnix_q36_memory_add",
    "ninnix_q36_memory_search",
    "ninnix_q36_run",
]
