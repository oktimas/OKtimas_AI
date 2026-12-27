"""LeanCTX integration for OKTIMAS (2942/550) — long-context.

Upstream : https://github.com/yvgude/lean-ctx
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | action_plan | long_context_probe | chunk | compress

What OKTIMAS does with it: Context gateway for AI systems: select task-relevant context and inspect recorded evidence.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2942, 'slug': 'yvgude/lean-ctx', 'name': 'LeanCTX', 'license': 'Apache-2.0', 'domain': 'long-context', 'summary': 'Context gateway for AI systems: select task-relevant context and inspect recorded evidence.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_yvgude_lean_ctx_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yvgude_lean_ctx_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yvgude_lean_ctx_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yvgude_lean_ctx_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yvgude_lean_ctx_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yvgude_lean_ctx_available",
    "yvgude_lean_ctx_get_info",
    "yvgude_lean_ctx_memory_add",
    "yvgude_lean_ctx_memory_search",
    "yvgude_lean_ctx_run",
]
