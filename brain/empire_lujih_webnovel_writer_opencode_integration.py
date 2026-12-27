"""Webnovel Writer Opencode integration for OKTIMAS (5859/550) — rag-graph.

Upstream : https://github.com/lujih/webnovel-writer-opencode
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 本项目是基于webnovel-writer 改编的 OpenCode 版本，目标是让用户在OpenCode 使用长篇网文创作系统，解决 AI 写作中的「遗忘」和「幻觉」问题，支持 200 万字量级 连载创作。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5859, 'slug': 'lujih/webnovel-writer-opencode', 'name': 'Webnovel Writer Opencode', 'license': 'GPL-3.0', 'domain': 'rag-graph', 'summary': '本项目是基于webnovel-writer 改编的 OpenCode 版本，目标是让用户在OpenCode 使用长篇网文创作系统，解决 AI 写作中的「遗忘」和「幻觉」问题，支持 200 万字量级 连载创作。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_lujih_webnovel_writer_opencode_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lujih_webnovel_writer_opencode_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lujih_webnovel_writer_opencode_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lujih_webnovel_writer_opencode_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lujih_webnovel_writer_opencode_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lujih_webnovel_writer_opencode_available",
    "lujih_webnovel_writer_opencode_get_info",
    "lujih_webnovel_writer_opencode_memory_add",
    "lujih_webnovel_writer_opencode_memory_search",
    "lujih_webnovel_writer_opencode_run",
]
