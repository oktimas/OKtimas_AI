"""GZH Design Skill integration for OKTIMAS (2795/550) — agent-skills.

Upstream : https://github.com/isjiamu/gzh-design-skill
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Agent skill that turns Markdown into paste-ready WeChat article HTML with themes and checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2795, 'slug': 'isjiamu/gzh-design-skill', 'name': 'GZH Design Skill', 'license': 'NOASSERTION', 'domain': 'agent-skills', 'summary': 'Agent skill that turns Markdown into paste-ready WeChat article HTML with themes and checks.', 'extra_ops': ['skill_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_isjiamu_gzh_design_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def isjiamu_gzh_design_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def isjiamu_gzh_design_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def isjiamu_gzh_design_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def isjiamu_gzh_design_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_isjiamu_gzh_design_skill_available",
    "isjiamu_gzh_design_skill_get_info",
    "isjiamu_gzh_design_skill_memory_add",
    "isjiamu_gzh_design_skill_memory_search",
    "isjiamu_gzh_design_skill_run",
]
