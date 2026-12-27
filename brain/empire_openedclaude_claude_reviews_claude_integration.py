"""Claude Reviews Claude integration for OKTIMAS (3155/550) — agent-architecture.

Upstream : https://github.com/openedclaude/claude-reviews-claude
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Claude reads its own source code — 17-chapter architectural deep-dive into Claude Code v2.1.88. EN/ZH bilingual.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3155, 'slug': 'openedclaude/claude-reviews-claude', 'name': 'Claude Reviews Claude', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Claude reads its own source code — 17-chapter architectural deep-dive into Claude Code v2.1.88. EN/ZH bilingual.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_openedclaude_claude_reviews_claude_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openedclaude_claude_reviews_claude_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openedclaude_claude_reviews_claude_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openedclaude_claude_reviews_claude_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openedclaude_claude_reviews_claude_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openedclaude_claude_reviews_claude_available",
    "openedclaude_claude_reviews_claude_get_info",
    "openedclaude_claude_reviews_claude_memory_add",
    "openedclaude_claude_reviews_claude_memory_search",
    "openedclaude_claude_reviews_claude_run",
]
