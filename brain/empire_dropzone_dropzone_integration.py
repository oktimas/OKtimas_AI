"""dropzone integration for OKTIMAS (383/8965) — ui-components.

Upstream : https://github.com/dropzone/dropzone
License  : MIT
Tier     : native-offline
Ops      : demo | component_adopt_plan | component_api_check | component_bundle_budget

What OKTIMAS does with it: Dropzone (dropzone) — design-system adoption plans, token/a11y checks and bundle budgets.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'dropzone/dropzone', 'name': 'dropzone', 'license': 'MIT', 'domain': 'ui-components', 'summary': 'Dropzone (dropzone) — design-system adoption plans, token/a11y checks and bundle budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)', 'link_status': 'ok', 'user_num': 383, 'list_id': '650', 'source': 'user list 650 (2026-12-10)', 'flag': '', 'num': 4599, 'github_full_name': 'enyo/dropzone', 'github_stars': 18402, 'github_language': 'JavaScript', 'size_kb': 11059, 'license_source': 'file', 'url': 'https://github.com/dropzone/dropzone'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
    "github_full_name": SPEC.get("github_full_name", ""),
    "github_stars": SPEC.get("github_stars", 0),
    "github_language": SPEC.get("github_language", ""),
}


def is_dropzone_dropzone_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dropzone_dropzone_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dropzone_dropzone_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dropzone_dropzone_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dropzone_dropzone_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dropzone_dropzone_available",
    "dropzone_dropzone_get_info",
    "dropzone_dropzone_memory_add",
    "dropzone_dropzone_memory_search",
    "dropzone_dropzone_run",
]
