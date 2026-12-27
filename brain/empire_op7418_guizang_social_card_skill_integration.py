"""guizang-social-card-skill integration for OKTIMAS (9549/550) — agent-sdk.

Upstream : https://github.com/op7418/guizang-social-card-skill
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: Guizang-social-card-skill (op7418) — SDK/UI integration planning over the public agent API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9549, 'slug': 'op7418/guizang-social-card-skill', 'name': 'guizang-social-card-skill', 'license': 'AGPL-3.0', 'domain': 'agent-sdk', 'summary': 'Guizang-social-card-skill (op7418) — SDK/UI integration planning over the public agent API.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_op7418_guizang_social_card_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def op7418_guizang_social_card_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def op7418_guizang_social_card_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def op7418_guizang_social_card_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def op7418_guizang_social_card_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_op7418_guizang_social_card_skill_available",
    "op7418_guizang_social_card_skill_get_info",
    "op7418_guizang_social_card_skill_memory_add",
    "op7418_guizang_social_card_skill_memory_search",
    "op7418_guizang_social_card_skill_run",
]
