"""markdown-it integration for OKTIMAS (1534/550) — markdown-render.

Upstream : https://github.com/markdown-it/markdown-it
License  : MIT
Tier     : native-offline
Ops      : demo | md_render_plan | md_safety_check | md_ast_audit

What OKTIMAS does with it: Fast markdown parser with a plugin ecosystem.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1534, 'slug': 'markdown-it/markdown-it', 'name': 'markdown-it', 'license': 'MIT', 'domain': 'markdown-render', 'summary': 'Fast markdown parser with a plugin ecosystem.', 'extra_ops': ['md_render_plan', 'md_safety_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_markdown_it_markdown_it_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def markdown_it_markdown_it_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def markdown_it_markdown_it_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def markdown_it_markdown_it_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def markdown_it_markdown_it_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_markdown_it_markdown_it_available",
    "markdown_it_markdown_it_get_info",
    "markdown_it_markdown_it_memory_add",
    "markdown_it_markdown_it_memory_search",
    "markdown_it_markdown_it_run",
]
