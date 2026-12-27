"""eclipse.platform.ui integration for OKTIMAS (4434/550) — editor-ide.

Upstream : https://github.com/eclipse-platform/eclipse.platform.ui
License  : EPL-2.0
Tier     : native-offline
Ops      : demo | editor_plan | editor_plugin_check | editor_budget

What OKTIMAS does with it: eclipse.platform.ui (eclipse-platform) — editor setup plans, plugin/config checks and memory budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4434, 'slug': 'eclipse-platform/eclipse.platform.ui', 'name': 'eclipse.platform.ui', 'license': 'EPL-2.0', 'domain': 'editor-ide', 'summary': 'eclipse.platform.ui (eclipse-platform) — editor setup plans, plugin/config checks and memory budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'EPL-2.0 (read from LICENSE)'}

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


def is_eclipse_platform_eclipse_platform_ui_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def eclipse_platform_eclipse_platform_ui_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def eclipse_platform_eclipse_platform_ui_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def eclipse_platform_eclipse_platform_ui_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def eclipse_platform_eclipse_platform_ui_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_eclipse_platform_eclipse_platform_ui_available",
    "eclipse_platform_eclipse_platform_ui_get_info",
    "eclipse_platform_eclipse_platform_ui_memory_add",
    "eclipse_platform_eclipse_platform_ui_memory_search",
    "eclipse_platform_eclipse_platform_ui_run",
]
