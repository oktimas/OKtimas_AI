"""wekan integration for OKTIMAS (3555/550) — telecom-oss.

Upstream : https://github.com/wekan/wekan
License  : MIT
Tier     : native-offline
Ops      : demo | usage_rating | sla_breach | capacity_plan | cdr_plan

What OKTIMAS does with it: FLOSS kanban, built with Meteor. Official Public Support at GitHub issues only. Official Private Pre-Paid Support at https://wekan.fi/commercial-support/ only. Translation PRs to imports/i18n/data/en.i18n.json, other translations at https://app.transifex.com/wekan/wekan . No telemetry.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3555, 'slug': 'wekan/wekan', 'name': 'wekan', 'license': 'MIT', 'domain': 'telecom-oss', 'summary': 'FLOSS kanban, built with Meteor. Official Public Support at GitHub issues only. Official Private Pre-Paid Support at https://wekan.fi/commercial-support/ only. Translation PRs to imports/i18n/data/en.i18n.json, other translations at https://app.transifex.com/wekan/wekan . No telemetry.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_wekan_wekan_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wekan_wekan_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wekan_wekan_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wekan_wekan_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wekan_wekan_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wekan_wekan_available",
    "wekan_wekan_get_info",
    "wekan_wekan_memory_add",
    "wekan_wekan_memory_search",
    "wekan_wekan_run",
]
