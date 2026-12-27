"""Scrapy Random Useragent integration for OKTIMAS (6840/550) — rag-graph.

Upstream : https://github.com/cnu/scrapy-random-useragent
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Scrapy Middleware to set a random User-Agent for every Request.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6840, 'slug': 'cnu/scrapy-random-useragent', 'name': 'Scrapy Random Useragent', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'Scrapy Middleware to set a random User-Agent for every Request.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_cnu_scrapy_random_useragent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cnu_scrapy_random_useragent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cnu_scrapy_random_useragent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cnu_scrapy_random_useragent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cnu_scrapy_random_useragent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cnu_scrapy_random_useragent_available",
    "cnu_scrapy_random_useragent_get_info",
    "cnu_scrapy_random_useragent_memory_add",
    "cnu_scrapy_random_useragent_memory_search",
    "cnu_scrapy_random_useragent_run",
]
