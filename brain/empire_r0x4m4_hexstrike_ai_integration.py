"""HexStrike AI integration for OKTIMAS (934/550) — security-ops.

Upstream : https://github.com/0x4m4/hexstrike-ai
License  : MIT
Tier     : native-offline
Ops      : demo | engagement_plan | ioc_extract | finding_triage | detonation_plan | attack_map

What OKTIMAS does with it: AI orchestration layer over security tooling (authorized only).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 934, 'slug': '0x4m4/hexstrike-ai', 'name': 'HexStrike AI', 'license': 'MIT', 'domain': 'security-ops', 'summary': 'AI orchestration layer over security tooling (authorized only).', 'extra_ops': ['engagement_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_r0x4m4_hexstrike_ai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def r0x4m4_hexstrike_ai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def r0x4m4_hexstrike_ai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def r0x4m4_hexstrike_ai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def r0x4m4_hexstrike_ai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_r0x4m4_hexstrike_ai_available",
    "r0x4m4_hexstrike_ai_get_info",
    "r0x4m4_hexstrike_ai_memory_add",
    "r0x4m4_hexstrike_ai_memory_search",
    "r0x4m4_hexstrike_ai_run",
]
