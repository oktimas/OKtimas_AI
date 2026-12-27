"""llama stack integration for OKTIMAS (154) — agent-architecture.

Upstream : https://github.com/meta-llama/llama-stack
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Llama Stack standardised API layer for agent applications.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'meta-llama/llama-stack', 'name': 'llama stack', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Llama Stack standardised API layer for agent applications.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)', 'link_status': 'ok', 'user_num': 154, 'list_id': '547', 'source': 'user list 547 (2026-12-06)', 'num': 1864, 'license_source': 'file', 'display_num': 154, 'url': 'https://github.com/meta-llama/llama-stack'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_meta_llama_llama_stack_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def meta_llama_llama_stack_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def meta_llama_llama_stack_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def meta_llama_llama_stack_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def meta_llama_llama_stack_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_meta_llama_llama_stack_available",
    "meta_llama_llama_stack_get_info",
    "meta_llama_llama_stack_memory_add",
    "meta_llama_llama_stack_memory_search",
    "meta_llama_llama_stack_run",
]
