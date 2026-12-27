"""FormKit integration for OKTIMAS (2766/550) — ui-framework.

Upstream : https://github.com/formkit/formkit
License  : MIT
Tier     : native-offline
Ops      : demo | template_plan | ui_plan | a11y_check | ui_budget

What OKTIMAS does with it: Form framework for coding agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2766, 'slug': 'formkit/formkit', 'name': 'FormKit', 'license': 'MIT', 'domain': 'ui-framework', 'summary': 'Form framework for coding agents.', 'extra_ops': ['template_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_formkit_formkit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def formkit_formkit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def formkit_formkit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def formkit_formkit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def formkit_formkit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_formkit_formkit_available",
    "formkit_formkit_get_info",
    "formkit_formkit_memory_add",
    "formkit_formkit_memory_search",
    "formkit_formkit_run",
]
