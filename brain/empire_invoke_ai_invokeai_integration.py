"""InvokeAI integration for OKTIMAS (6110/550) — image.

Upstream : https://github.com/invoke-ai/InvokeAI
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | image_plan | enhance_plan | augment_plan

What OKTIMAS does with it: InvokeAI (invoke-ai) — generation/enhance plan and augmentation budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6110, 'slug': 'invoke-ai/InvokeAI', 'name': 'InvokeAI', 'license': 'Apache-2.0', 'domain': 'image', 'summary': 'InvokeAI (invoke-ai) — generation/enhance plan and augmentation budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_invoke_ai_invokeai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def invoke_ai_invokeai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def invoke_ai_invokeai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def invoke_ai_invokeai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def invoke_ai_invokeai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_invoke_ai_invokeai_available",
    "invoke_ai_invokeai_get_info",
    "invoke_ai_invokeai_memory_add",
    "invoke_ai_invokeai_memory_search",
    "invoke_ai_invokeai_run",
]
