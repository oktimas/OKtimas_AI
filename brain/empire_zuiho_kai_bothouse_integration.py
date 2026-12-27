"""Bothouse integration for OKTIMAS (11136/550) — memory.

Upstream : https://github.com/zuiho-kai/bothouse
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: 住在你群聊里的AI团队：自己分活，记得学过的东西，替你把事干完。个人/团队可用的组织智能体。| An AI team that lives in your group chat: it splits the work, remembers what it learns, and gets it done for you. An organizational agent for individuals and teams.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11136, 'slug': 'zuiho-kai/bothouse', 'name': 'Bothouse', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': '住在你群聊里的AI团队：自己分活，记得学过的东西，替你把事干完。个人/团队可用的组织智能体。| An AI team that lives in your group chat: it splits the work, remembers what it learns, and gets it done for you. An organizational agent for individuals and teams.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_zuiho_kai_bothouse_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zuiho_kai_bothouse_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zuiho_kai_bothouse_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zuiho_kai_bothouse_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zuiho_kai_bothouse_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zuiho_kai_bothouse_available",
    "zuiho_kai_bothouse_get_info",
    "zuiho_kai_bothouse_memory_add",
    "zuiho_kai_bothouse_memory_search",
    "zuiho_kai_bothouse_run",
]
