"""Jaz integration for OKTIMAS (6946/550) — agent-society.

Upstream : https://github.com/jaz-lang/jaz
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: An LLM with arbitrary Python objects as inputs/output. A minimalist agent framework with maximal expressivity.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6946, 'slug': 'jaz-lang/jaz', 'name': 'Jaz', 'license': 'Apache-2.0', 'domain': 'agent-society', 'summary': 'An LLM with arbitrary Python objects as inputs/output. A minimalist agent framework with maximal expressivity.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_jaz_lang_jaz_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jaz_lang_jaz_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jaz_lang_jaz_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jaz_lang_jaz_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jaz_lang_jaz_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jaz_lang_jaz_available",
    "jaz_lang_jaz_get_info",
    "jaz_lang_jaz_memory_add",
    "jaz_lang_jaz_memory_search",
    "jaz_lang_jaz_run",
]
