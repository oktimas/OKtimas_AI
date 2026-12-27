"""SponsorBlock integration for OKTIMAS (4782/550) — social-frontends.

Upstream : https://github.com/ajayyy/SponsorBlock
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | frontend_plan | feed_check | instance_budget

What OKTIMAS does with it: SponsorBlock (ajayyy) — alternative-frontend plans, feed compatibility checks and instance budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4782, 'slug': 'ajayyy/SponsorBlock', 'name': 'SponsorBlock', 'license': 'GPL-3.0', 'domain': 'social-frontends', 'summary': 'SponsorBlock (ajayyy) — alternative-frontend plans, feed compatibility checks and instance budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_ajayyy_sponsorblock_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ajayyy_sponsorblock_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ajayyy_sponsorblock_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ajayyy_sponsorblock_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ajayyy_sponsorblock_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ajayyy_sponsorblock_available",
    "ajayyy_sponsorblock_get_info",
    "ajayyy_sponsorblock_memory_add",
    "ajayyy_sponsorblock_memory_search",
    "ajayyy_sponsorblock_run",
]
