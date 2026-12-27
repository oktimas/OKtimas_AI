"""Context Attachment Manager integration for OKTIMAS (3694/550) — memory.

Upstream : https://github.com/chipfighter/context-attachment-manager
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Multimodal context management for long AI agent tasks. Codex and Claude Code can retrieve original images after compaction. Codex can also look up exact tool log lines. Reuse selected drafts across agents. Node.js SDK in preview.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3694, 'slug': 'chipfighter/context-attachment-manager', 'name': 'Context Attachment Manager', 'license': 'MIT', 'domain': 'memory', 'summary': 'Multimodal context management for long AI agent tasks. Codex and Claude Code can retrieve original images after compaction. Codex can also look up exact tool log lines. Reuse selected drafts across agents. Node.js SDK in preview.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_chipfighter_context_attachment_manager_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chipfighter_context_attachment_manager_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chipfighter_context_attachment_manager_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chipfighter_context_attachment_manager_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chipfighter_context_attachment_manager_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chipfighter_context_attachment_manager_available",
    "chipfighter_context_attachment_manager_get_info",
    "chipfighter_context_attachment_manager_memory_add",
    "chipfighter_context_attachment_manager_memory_search",
    "chipfighter_context_attachment_manager_run",
]
