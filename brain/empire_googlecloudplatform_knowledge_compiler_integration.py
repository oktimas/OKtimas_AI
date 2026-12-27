"""Knowledge Compiler integration for OKTIMAS (10121/550) — memory.

Upstream : https://github.com/GoogleCloudPlatform/knowledge-compiler
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Give AI coding agents persistent, local memory across sessions: compile decks, PDFs, docs, and chats into an OKF v0.3 Markdown wiki and 3D WebGL graph.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10121, 'slug': 'GoogleCloudPlatform/knowledge-compiler', 'name': 'Knowledge Compiler', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': 'Give AI coding agents persistent, local memory across sessions: compile decks, PDFs, docs, and chats into an OKF v0.3 Markdown wiki and 3D WebGL graph.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_googlecloudplatform_knowledge_compiler_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def googlecloudplatform_knowledge_compiler_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def googlecloudplatform_knowledge_compiler_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def googlecloudplatform_knowledge_compiler_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def googlecloudplatform_knowledge_compiler_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_googlecloudplatform_knowledge_compiler_available",
    "googlecloudplatform_knowledge_compiler_get_info",
    "googlecloudplatform_knowledge_compiler_memory_add",
    "googlecloudplatform_knowledge_compiler_memory_search",
    "googlecloudplatform_knowledge_compiler_run",
]
