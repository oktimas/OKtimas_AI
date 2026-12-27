"""React Admin integration for OKTIMAS (1528/550) — design-system.

Upstream : https://github.com/marmelab/react-admin
License  : MIT
Tier     : native-offline
Ops      : demo | table_plan | table_ui_plan | design_token_plan | component_audit | theme_contrast_check

What OKTIMAS does with it: Frontend framework for admin apps with data providers.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1528, 'slug': 'marmelab/react-admin', 'name': 'React Admin', 'license': 'MIT', 'domain': 'design-system', 'summary': 'Frontend framework for admin apps with data providers.', 'extra_ops': ['table_plan', 'table_ui_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_marmelab_react_admin_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def marmelab_react_admin_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def marmelab_react_admin_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def marmelab_react_admin_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def marmelab_react_admin_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_marmelab_react_admin_available",
    "marmelab_react_admin_get_info",
    "marmelab_react_admin_memory_add",
    "marmelab_react_admin_memory_search",
    "marmelab_react_admin_run",
]
