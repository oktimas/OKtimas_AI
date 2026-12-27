"""buttercup-desktop integration for OKTIMAS (4748/550) — secrets-privacy.

Upstream : https://github.com/buttercup/buttercup-desktop
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | vault_plan | vault_check | secret_rotation_budget

What OKTIMAS does with it: Buttercup-desktop (buttercup) — vault deployment plans, credential policy checks and rotation budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4748, 'slug': 'buttercup/buttercup-desktop', 'name': 'buttercup-desktop', 'license': 'GPL-3.0', 'domain': 'secrets-privacy', 'summary': 'Buttercup-desktop (buttercup) — vault deployment plans, credential policy checks and rotation budgets.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_buttercup_buttercup_desktop_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def buttercup_buttercup_desktop_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def buttercup_buttercup_desktop_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def buttercup_buttercup_desktop_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def buttercup_buttercup_desktop_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_buttercup_buttercup_desktop_available",
    "buttercup_buttercup_desktop_get_info",
    "buttercup_buttercup_desktop_memory_add",
    "buttercup_buttercup_desktop_memory_search",
    "buttercup_buttercup_desktop_run",
]
