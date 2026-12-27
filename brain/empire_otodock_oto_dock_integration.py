"""Oto Dock integration for OKTIMAS (6585/550) — planning.

Upstream : https://github.com/OtoDock/oto-dock
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | config_review

What OKTIMAS does with it: The self-hosted platform for your company's AI agents. Your team builds them on Claude Code, Codex or local models, and they work in chats, on schedules, on the phone and on your own machines.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6585, 'slug': 'OtoDock/oto-dock', 'name': 'Oto Dock', 'license': 'NOASSERTION', 'domain': 'planning', 'summary': "The self-hosted platform for your company's AI agents. Your team builds them on Claude Code, Codex or local models, and they work in chats, on schedules, on the phone and on your own machines.", 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_otodock_oto_dock_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def otodock_oto_dock_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def otodock_oto_dock_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def otodock_oto_dock_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def otodock_oto_dock_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_otodock_oto_dock_available",
    "otodock_oto_dock_get_info",
    "otodock_oto_dock_memory_add",
    "otodock_oto_dock_memory_search",
    "otodock_oto_dock_run",
]
