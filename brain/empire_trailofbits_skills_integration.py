"""skills integration for OKTIMAS (9526/550) — security-ops.

Upstream : https://github.com/trailofbits/skills
License  : CC-BY-SA-4.0
Tier     : native-offline
Ops      : demo | ioc_extract | engagement_plan | finding_triage | detonation_plan | attack_map

What OKTIMAS does with it: Skills (trailofbits) — guardrail, injection and safety-policy checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9526, 'slug': 'trailofbits/skills', 'name': 'skills', 'license': 'CC-BY-SA-4.0', 'domain': 'security-ops', 'summary': 'Skills (trailofbits) — guardrail, injection and safety-policy checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution Share Alike 4.0 International'}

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


def is_trailofbits_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def trailofbits_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def trailofbits_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def trailofbits_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def trailofbits_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_trailofbits_skills_available",
    "trailofbits_skills_get_info",
    "trailofbits_skills_memory_add",
    "trailofbits_skills_memory_search",
    "trailofbits_skills_run",
]
