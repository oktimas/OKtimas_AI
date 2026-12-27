"""we-mp-rss integration for OKTIMAS (2674/550) — web-extract.

Upstream : https://github.com/rachelos/we-mp-rss
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | extract_text | extract_links | page_metadata | html_clean

What OKTIMAS does with it: WeChat official-account assistant: converts articles to Markdown/PDF, schedules subscriptions and generates RSS/webhooks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2674, 'slug': 'rachelos/we-mp-rss', 'name': 'we-mp-rss', 'license': 'NOASSERTION', 'domain': 'web-extract', 'summary': 'WeChat official-account assistant: converts articles to Markdown/PDF, schedules subscriptions and generates RSS/webhooks.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_rachelos_we_mp_rss_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rachelos_we_mp_rss_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rachelos_we_mp_rss_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rachelos_we_mp_rss_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rachelos_we_mp_rss_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rachelos_we_mp_rss_available",
    "rachelos_we_mp_rss_get_info",
    "rachelos_we_mp_rss_memory_add",
    "rachelos_we_mp_rss_memory_search",
    "rachelos_we_mp_rss_run",
]
