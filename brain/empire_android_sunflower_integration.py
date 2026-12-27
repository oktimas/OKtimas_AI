"""Sunflower integration for OKTIMAS (7299/550) — desktop-app.

Upstream : https://github.com/android/sunflower
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | desktop_plan | bundle_plan | sign_plan | runtime_budget

What OKTIMAS does with it: Sunflower (android) — desktop/mobile build matrix, bundling and runtime budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7299, 'slug': 'android/sunflower', 'name': 'Sunflower', 'license': 'Apache-2.0', 'domain': 'desktop-app', 'summary': 'Sunflower (android) — desktop/mobile build matrix, bundling and runtime budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_android_sunflower_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def android_sunflower_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def android_sunflower_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def android_sunflower_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def android_sunflower_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_android_sunflower_available",
    "android_sunflower_get_info",
    "android_sunflower_memory_add",
    "android_sunflower_memory_search",
    "android_sunflower_run",
]
