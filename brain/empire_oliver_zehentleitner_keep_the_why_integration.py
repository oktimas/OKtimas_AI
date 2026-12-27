"""Keep The Why integration for OKTIMAS (5579/550) — memory.

Upstream : https://github.com/oliver-zehentleitner/keep-the-why
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: The why layer of repo-native project memory: the reasoning behind a codebase as Markdown in the repo, versioned by Git, for coding agents and humans, so nothing rejected is proposed twice. No database, no daemon, no account.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5579, 'slug': 'oliver-zehentleitner/keep-the-why', 'name': 'Keep The Why', 'license': 'MIT', 'domain': 'memory', 'summary': 'The why layer of repo-native project memory: the reasoning behind a codebase as Markdown in the repo, versioned by Git, for coding agents and humans, so nothing rejected is proposed twice. No database, no daemon, no account.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_oliver_zehentleitner_keep_the_why_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def oliver_zehentleitner_keep_the_why_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def oliver_zehentleitner_keep_the_why_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def oliver_zehentleitner_keep_the_why_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def oliver_zehentleitner_keep_the_why_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_oliver_zehentleitner_keep_the_why_available",
    "oliver_zehentleitner_keep_the_why_get_info",
    "oliver_zehentleitner_keep_the_why_memory_add",
    "oliver_zehentleitner_keep_the_why_memory_search",
    "oliver_zehentleitner_keep_the_why_run",
]
