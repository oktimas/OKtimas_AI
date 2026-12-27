"""lightning-thunder integration for OKTIMAS (6167/550) — training-systems.

Upstream : https://github.com/Lightning-AI/lightning-thunder
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | config_review | train_plan | parallel_plan

What OKTIMAS does with it: lightning-thunder (Lightning-AI) — training config review, parallel plan and throughput/memory budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6167, 'slug': 'Lightning-AI/lightning-thunder', 'name': 'lightning-thunder', 'license': 'Apache-2.0', 'domain': 'training-systems', 'summary': 'lightning-thunder (Lightning-AI) — training config review, parallel plan and throughput/memory budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_lightning_ai_lightning_thunder_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lightning_ai_lightning_thunder_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lightning_ai_lightning_thunder_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lightning_ai_lightning_thunder_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lightning_ai_lightning_thunder_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lightning_ai_lightning_thunder_available",
    "lightning_ai_lightning_thunder_get_info",
    "lightning_ai_lightning_thunder_memory_add",
    "lightning_ai_lightning_thunder_memory_search",
    "lightning_ai_lightning_thunder_run",
]
