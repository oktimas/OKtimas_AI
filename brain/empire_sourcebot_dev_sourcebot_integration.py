"""Sourcebot integration for OKTIMAS (2926/550) — code-intel.

Upstream : https://github.com/sourcebot-dev/sourcebot
License  : MIT
Tier     : native-offline
Ops      : demo | action_plan | symbol_index | refs | ast_query | rewrite_plan | lsp_capabilities | code_search

What OKTIMAS does with it: Self-hosted tool that helps humans and agents understand your codebase.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2926, 'slug': 'sourcebot-dev/sourcebot', 'name': 'Sourcebot', 'license': 'MIT', 'domain': 'code-intel', 'summary': 'Self-hosted tool that helps humans and agents understand your codebase.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_sourcebot_dev_sourcebot_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sourcebot_dev_sourcebot_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sourcebot_dev_sourcebot_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sourcebot_dev_sourcebot_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sourcebot_dev_sourcebot_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sourcebot_dev_sourcebot_available",
    "sourcebot_dev_sourcebot_get_info",
    "sourcebot_dev_sourcebot_memory_add",
    "sourcebot_dev_sourcebot_memory_search",
    "sourcebot_dev_sourcebot_run",
]
