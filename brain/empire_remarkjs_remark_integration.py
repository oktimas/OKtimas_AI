"""remark integration for OKTIMAS (1533/550) — markdown-render.

Upstream : https://github.com/remarkjs/remark
License  : MIT
Tier     : native-offline
Ops      : demo | md_render_plan | md_ast_audit | md_safety_check

What OKTIMAS does with it: Pluggable markdown processor built on a shared AST.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1533, 'slug': 'remarkjs/remark', 'name': 'remark', 'license': 'MIT', 'domain': 'markdown-render', 'summary': 'Pluggable markdown processor built on a shared AST.', 'extra_ops': ['md_render_plan', 'md_ast_audit'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from license)'}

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


def is_remarkjs_remark_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def remarkjs_remark_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def remarkjs_remark_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def remarkjs_remark_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def remarkjs_remark_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_remarkjs_remark_available",
    "remarkjs_remark_get_info",
    "remarkjs_remark_memory_add",
    "remarkjs_remark_memory_search",
    "remarkjs_remark_run",
]
