"""Integuru integration for OKTIMAS (2762/550) — reverse-engineering.

Upstream : https://github.com/Integuru-AI/Integuru
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | action_plan | re_session_plan | re_binary_check | re_budget

What OKTIMAS does with it: AI agent that builds permissionless integrations by reverse engineering platforms' internal APIs.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2762, 'slug': 'Integuru-AI/Integuru', 'name': 'Integuru', 'license': 'AGPL-3.0', 'domain': 'reverse-engineering', 'summary': "AI agent that builds permissionless integrations by reverse engineering platforms' internal APIs.", 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_integuru_ai_integuru_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def integuru_ai_integuru_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def integuru_ai_integuru_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def integuru_ai_integuru_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def integuru_ai_integuru_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_integuru_ai_integuru_available",
    "integuru_ai_integuru_get_info",
    "integuru_ai_integuru_memory_add",
    "integuru_ai_integuru_memory_search",
    "integuru_ai_integuru_run",
]
