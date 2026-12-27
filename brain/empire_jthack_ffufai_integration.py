"""ffufai integration for OKTIMAS (157/309) — security-ops.

Upstream : https://github.com/jthack/ffufai
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | ioc_extract | engagement_plan | finding_triage | detonation_plan | attack_map

What OKTIMAS does with it: Ffufai (jthack) — guardrail, injection and safety-policy checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'jthack/ffufai', 'name': 'ffufai', 'license': 'unverified', 'domain': 'security-ops', 'summary': 'Ffufai (jthack) — guardrail, injection and safety-policy checks.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 157, 'list_id': '650b', 'source': 'user list 650b (2026-12-10)', 'flag': '', 'num': 5107, 'url': 'https://github.com/jthack/ffufai'}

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
}


def is_jthack_ffufai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jthack_ffufai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jthack_ffufai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jthack_ffufai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jthack_ffufai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_jthack_ffufai_available", "jthack_ffufai_get_info",
    "jthack_ffufai_memory_add", "jthack_ffufai_memory_search", "jthack_ffufai_run",
]
