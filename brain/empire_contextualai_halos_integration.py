"""HALOs integration for OKTIMAS (128/550) — post-training-rl.

Upstream : https://github.com/ContextualAI/HALOs
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | loss | preference_audit | rl_recipe | config_review | train_plan | dataset_audit

What OKTIMAS does with it: HALOs (ContextualAI) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 128, 'slug': 'ContextualAI/HALOs', 'name': 'HALOs', 'license': 'Apache-2.0', 'domain': 'post-training-rl', 'summary': 'HALOs (ContextualAI) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['loss', 'preference_audit', 'rl_recipe'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_contextualai_halos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def contextualai_halos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def contextualai_halos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def contextualai_halos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def contextualai_halos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_contextualai_halos_available",
    "contextualai_halos_get_info",
    "contextualai_halos_memory_add",
    "contextualai_halos_memory_search",
    "contextualai_halos_run",
]
