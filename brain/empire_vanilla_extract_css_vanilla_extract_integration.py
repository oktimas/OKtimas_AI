"""vanilla-extract integration for OKTIMAS (4734/550) — js-toolchain.

Upstream : https://github.com/vanilla-extract-css/vanilla-extract
License  : MIT
Tier     : native-offline
Ops      : demo | bundle_plan | bundle_budget | config_check

What OKTIMAS does with it: Vanilla-extract (vanilla-extract-css) — build plans, bundle-size budgets and config checks for the JS toolchain.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4734, 'slug': 'vanilla-extract-css/vanilla-extract', 'name': 'vanilla-extract', 'license': 'MIT', 'domain': 'js-toolchain', 'summary': 'Vanilla-extract (vanilla-extract-css) — build plans, bundle-size budgets and config checks for the JS toolchain.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_vanilla_extract_css_vanilla_extract_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vanilla_extract_css_vanilla_extract_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vanilla_extract_css_vanilla_extract_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vanilla_extract_css_vanilla_extract_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vanilla_extract_css_vanilla_extract_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vanilla_extract_css_vanilla_extract_available",
    "vanilla_extract_css_vanilla_extract_get_info",
    "vanilla_extract_css_vanilla_extract_memory_add",
    "vanilla_extract_css_vanilla_extract_memory_search",
    "vanilla_extract_css_vanilla_extract_run",
]
