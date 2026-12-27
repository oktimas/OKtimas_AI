"""Chakra UI integration for OKTIMAS (1511/550) — design-system.

Upstream : https://github.com/chakra-ui/chakra-ui
License  : MIT
Tier     : native-offline
Ops      : demo | component_audit | design_token_plan | table_ui_plan | theme_contrast_check

What OKTIMAS does with it: Accessible React components with style props and theming.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1511, 'slug': 'chakra-ui/chakra-ui', 'name': 'Chakra UI', 'license': 'MIT', 'domain': 'design-system', 'summary': 'Accessible React components with style props and theming.', 'extra_ops': ['component_audit', 'design_token_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_chakra_ui_chakra_ui_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chakra_ui_chakra_ui_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chakra_ui_chakra_ui_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chakra_ui_chakra_ui_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chakra_ui_chakra_ui_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chakra_ui_chakra_ui_available",
    "chakra_ui_chakra_ui_get_info",
    "chakra_ui_chakra_ui_memory_add",
    "chakra_ui_chakra_ui_memory_search",
    "chakra_ui_chakra_ui_run",
]
