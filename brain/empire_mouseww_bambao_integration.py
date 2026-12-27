"""Bambao integration for OKTIMAS (6480/550) — prompt-optimization.

Upstream : https://github.com/Mouseww/Bambao
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 你的个人 AI Agent：交代一句，它去做完。电脑、手机、飞书和 Telegram 里都能接着管，多 bot 分工、会话可共享给同事，可随时切换 Claude Code、Codex、OpenCode。开源可自托管。| Your personal AI agent: hand it a task and it sees it through, from desktop, phone or chat apps (Feishu, Telegram). Specialist…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6480, 'slug': 'Mouseww/Bambao', 'name': 'Bambao', 'license': 'AGPL-3.0', 'domain': 'prompt-optimization', 'summary': '你的个人 AI Agent：交代一句，它去做完。电脑、手机、飞书和 Telegram 里都能接着管，多 bot 分工、会话可共享给同事，可随时切换 Claude Code、Codex、OpenCode。开源可自托管。| Your personal AI agent: hand it a task and it sees it through, from desktop, phone or chat apps (Feishu, Telegram). Specialist…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_mouseww_bambao_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mouseww_bambao_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mouseww_bambao_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mouseww_bambao_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mouseww_bambao_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mouseww_bambao_available",
    "mouseww_bambao_get_info",
    "mouseww_bambao_memory_add",
    "mouseww_bambao_memory_search",
    "mouseww_bambao_run",
]
