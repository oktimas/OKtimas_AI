"""Design Council integration for OKTIMAS (6384/550) — agent-society.

Upstream : https://github.com/sjsyrek/design-council
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Claude Code plugin: a council of role-specialized Claude agents (11 default seats, 6 opt-ins, sized to the decision) debates a cross-domain decision or audits a codebase in real time; the invoking Claude acts as CEO and writes a one-page…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6384, 'slug': 'sjsyrek/design-council', 'name': 'Design Council', 'license': 'MIT', 'domain': 'agent-society', 'summary': 'Claude Code plugin: a council of role-specialized Claude agents (11 default seats, 6 opt-ins, sized to the decision) debates a cross-domain decision or audits a codebase in real time; the invoking Claude acts as CEO and writes a one-page…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_sjsyrek_design_council_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sjsyrek_design_council_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sjsyrek_design_council_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sjsyrek_design_council_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sjsyrek_design_council_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sjsyrek_design_council_available",
    "sjsyrek_design_council_get_info",
    "sjsyrek_design_council_memory_add",
    "sjsyrek_design_council_memory_search",
    "sjsyrek_design_council_run",
]
