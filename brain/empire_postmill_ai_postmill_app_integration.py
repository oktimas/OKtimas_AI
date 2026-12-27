"""Postmill App integration for OKTIMAS (11237/550) — planning.

Upstream : https://github.com/postmill-ai/postmill-app
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | config_review

What OKTIMAS does with it: Open-source social media management platform with an integrated Creative Suite. Design, publish, schedule, and engage across 45+ channels with AI-powered tools. Self-host or use Postmill Cloud.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11237, 'slug': 'postmill-ai/postmill-app', 'name': 'Postmill App', 'license': 'AGPL-3.0', 'domain': 'planning', 'summary': 'Open-source social media management platform with an integrated Creative Suite. Design, publish, schedule, and engage across 45+ channels with AI-powered tools. Self-host or use Postmill Cloud.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_postmill_ai_postmill_app_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def postmill_ai_postmill_app_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def postmill_ai_postmill_app_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def postmill_ai_postmill_app_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def postmill_ai_postmill_app_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_postmill_ai_postmill_app_available",
    "postmill_ai_postmill_app_get_info",
    "postmill_ai_postmill_app_memory_add",
    "postmill_ai_postmill_app_memory_search",
    "postmill_ai_postmill_app_run",
]
