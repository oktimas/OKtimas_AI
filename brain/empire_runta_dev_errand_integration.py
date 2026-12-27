"""Errand integration for OKTIMAS (6299/550) — agent-architecture.

Upstream : https://github.com/runta-dev/errand
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: An open-source take on Grok Bot/Muse. Persistent AI teammates with their own cloud computers, powered by Runta.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6299, 'slug': 'runta-dev/errand', 'name': 'Errand', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': 'An open-source take on Grok Bot/Muse. Persistent AI teammates with their own cloud computers, powered by Runta.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_runta_dev_errand_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def runta_dev_errand_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def runta_dev_errand_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def runta_dev_errand_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def runta_dev_errand_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_runta_dev_errand_available",
    "runta_dev_errand_get_info",
    "runta_dev_errand_memory_add",
    "runta_dev_errand_memory_search",
    "runta_dev_errand_run",
]
