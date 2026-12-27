"""Dispatchseo integration for OKTIMAS (5727/550) — agent-architecture.

Upstream : https://github.com/NeoZi12/dispatchseo
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Free SEO autopilot: researched articles published to your site, for any site in a GitHub repo, including Lovable sites. Hosted at dispatchseo.com (2 free articles per month), or self-host this repo and drive it with Claude Code, Codex or…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5727, 'slug': 'NeoZi12/dispatchseo', 'name': 'Dispatchseo', 'license': 'AGPL-3.0', 'domain': 'agent-architecture', 'summary': 'Free SEO autopilot: researched articles published to your site, for any site in a GitHub repo, including Lovable sites. Hosted at dispatchseo.com (2 free articles per month), or self-host this repo and drive it with Claude Code, Codex or…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_neozi12_dispatchseo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def neozi12_dispatchseo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def neozi12_dispatchseo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def neozi12_dispatchseo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def neozi12_dispatchseo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_neozi12_dispatchseo_available",
    "neozi12_dispatchseo_get_info",
    "neozi12_dispatchseo_memory_add",
    "neozi12_dispatchseo_memory_search",
    "neozi12_dispatchseo_run",
]
