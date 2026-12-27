"""AIGC Interview Book integration for OKTIMAS (2683/550) — docs-tooling.

Upstream : https://github.com/WeThinkIn/AIGC-Interview-Book
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | docs_plan | docs_check | docs_site_matrix

What OKTIMAS does with it: AIGC / LLM / AI-agent algorithm-engineer interview resource platform.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2683, 'slug': 'WeThinkIn/AIGC-Interview-Book', 'name': 'AIGC Interview Book', 'license': 'GPL-3.0', 'domain': 'docs-tooling', 'summary': 'AIGC / LLM / AI-agent algorithm-engineer interview resource platform.', 'extra_ops': ['docs_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_wethinkin_aigc_interview_book_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wethinkin_aigc_interview_book_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wethinkin_aigc_interview_book_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wethinkin_aigc_interview_book_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wethinkin_aigc_interview_book_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wethinkin_aigc_interview_book_available",
    "wethinkin_aigc_interview_book_get_info",
    "wethinkin_aigc_interview_book_memory_add",
    "wethinkin_aigc_interview_book_memory_search",
    "wethinkin_aigc_interview_book_run",
]
