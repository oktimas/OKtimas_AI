"""water.css integration for OKTIMAS (4194/550) — css-framework.

Upstream : https://github.com/kognise/water.css
License  : MIT
Tier     : native-offline
Ops      : demo | css_plan | token_check | css_budget

What OKTIMAS does with it: water.css (kognise) — design-token plans, class/config validation and bundle-size budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4194, 'slug': 'kognise/water.css', 'name': 'water.css', 'license': 'MIT', 'domain': 'css-framework', 'summary': 'water.css (kognise) — design-token plans, class/config validation and bundle-size budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_kognise_water_css_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kognise_water_css_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kognise_water_css_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kognise_water_css_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kognise_water_css_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kognise_water_css_available",
    "kognise_water_css_get_info",
    "kognise_water_css_memory_add",
    "kognise_water_css_memory_search",
    "kognise_water_css_run",
]
