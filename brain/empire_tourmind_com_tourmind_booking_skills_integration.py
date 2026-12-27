"""Tourmind-Booking-Skills integration for OKTIMAS (451/463) — agent-skills.

Upstream : https://github.com/tourmind-com/Tourmind-Booking-Skills
License  : MIT (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Tourmind-Booking-Skills (tourmind-com) — skill package plan, SKILL.md trigger check and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10204, 'slug': 'tourmind-com/Tourmind-Booking-Skills', 'name': 'Tourmind-Booking-Skills', 'license': 'MIT', 'domain': 'agent-skills', 'summary': 'Tourmind-Booking-Skills (tourmind-com) — skill package plan, SKILL.md trigger check and context budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 451, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/tourmind-com/Tourmind-Booking-Skills'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_tourmind_com_tourmind_booking_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tourmind_com_tourmind_booking_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tourmind_com_tourmind_booking_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tourmind_com_tourmind_booking_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tourmind_com_tourmind_booking_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tourmind_com_tourmind_booking_skills_available",
    "tourmind_com_tourmind_booking_skills_get_info",
    "tourmind_com_tourmind_booking_skills_memory_add",
    "tourmind_com_tourmind_booking_skills_memory_search",
    "tourmind_com_tourmind_booking_skills_run",
]
