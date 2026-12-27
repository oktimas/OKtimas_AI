"""Simple Icons integration for OKTIMAS (1505/550) — design-system.

Upstream : https://github.com/simple-icons/simple-icons
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | component_audit | design_token_plan | table_ui_plan | theme_contrast_check

What OKTIMAS does with it: SVG icons for brands and products.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1505, 'slug': 'simple-icons/simple-icons', 'name': 'Simple Icons', 'license': 'CC0-1.0', 'domain': 'design-system', 'summary': 'SVG icons for brands and products.', 'extra_ops': ['component_audit'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC0-1.0 (read from LICENSE.md)'}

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


def is_simple_icons_simple_icons_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def simple_icons_simple_icons_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def simple_icons_simple_icons_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def simple_icons_simple_icons_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def simple_icons_simple_icons_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_simple_icons_simple_icons_available",
    "simple_icons_simple_icons_get_info",
    "simple_icons_simple_icons_memory_add",
    "simple_icons_simple_icons_memory_search",
    "simple_icons_simple_icons_run",
]
