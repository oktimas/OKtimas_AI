"""axolotl integration for OKTIMAS (5525/550) — post-training-rl.

Upstream : https://github.com/axolotl-ai-cloud/axolotl
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit

What OKTIMAS does with it: Axolotl (axolotl-ai-cloud) — training config review, parallel plan and dataset audit for post-training.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5525, 'slug': 'axolotl-ai-cloud/axolotl', 'name': 'axolotl', 'license': 'Apache-2.0', 'domain': 'post-training-rl', 'summary': 'Axolotl (axolotl-ai-cloud) — training config review, parallel plan and dataset audit for post-training.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_axolotl_ai_cloud_axolotl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def axolotl_ai_cloud_axolotl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def axolotl_ai_cloud_axolotl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def axolotl_ai_cloud_axolotl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def axolotl_ai_cloud_axolotl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_axolotl_ai_cloud_axolotl_available",
    "axolotl_ai_cloud_axolotl_get_info",
    "axolotl_ai_cloud_axolotl_memory_add",
    "axolotl_ai_cloud_axolotl_memory_search",
    "axolotl_ai_cloud_axolotl_run",
]
