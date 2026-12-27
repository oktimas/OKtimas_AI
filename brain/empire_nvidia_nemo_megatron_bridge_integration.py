"""Megatron-Bridge integration for OKTIMAS (6163/550) — training-systems.

Upstream : https://github.com/NVIDIA-NeMo/Megatron-Bridge
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | config_review | train_plan | parallel_plan

What OKTIMAS does with it: Megatron-Bridge (NVIDIA-NeMo) — training config review, parallel plan and throughput/memory budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6163, 'slug': 'NVIDIA-NeMo/Megatron-Bridge', 'name': 'Megatron-Bridge', 'license': 'Apache-2.0', 'domain': 'training-systems', 'summary': 'Megatron-Bridge (NVIDIA-NeMo) — training config review, parallel plan and throughput/memory budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_nvidia_nemo_megatron_bridge_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nvidia_nemo_megatron_bridge_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nvidia_nemo_megatron_bridge_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nvidia_nemo_megatron_bridge_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nvidia_nemo_megatron_bridge_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nvidia_nemo_megatron_bridge_available",
    "nvidia_nemo_megatron_bridge_get_info",
    "nvidia_nemo_megatron_bridge_memory_add",
    "nvidia_nemo_megatron_bridge_memory_search",
    "nvidia_nemo_megatron_bridge_run",
]
