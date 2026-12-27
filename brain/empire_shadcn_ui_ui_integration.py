"""ui integration for OKTIMAS (4186/550) — ui-framework.

Upstream : https://github.com/shadcn-ui/ui
License  : MIT
Tier     : native-offline
Ops      : demo | ui_plan | a11y_check | ui_budget

What OKTIMAS does with it: ui (shadcn-ui) — component-system plans, accessibility checks and bundle budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4186, 'slug': 'shadcn-ui/ui', 'name': 'ui', 'license': 'MIT', 'domain': 'ui-framework', 'summary': 'ui (shadcn-ui) — component-system plans, accessibility checks and bundle budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_shadcn_ui_ui_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shadcn_ui_ui_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shadcn_ui_ui_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shadcn_ui_ui_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shadcn_ui_ui_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shadcn_ui_ui_available",
    "shadcn_ui_ui_get_info",
    "shadcn_ui_ui_memory_add",
    "shadcn_ui_ui_memory_search",
    "shadcn_ui_ui_run",
]
