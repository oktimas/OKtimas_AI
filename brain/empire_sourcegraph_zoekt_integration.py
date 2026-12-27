"""Zoekt integration for OKTIMAS (756/550) — code-intel.

Upstream : https://github.com/sourcegraph/zoekt
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | code_search | symbol_index | refs | ast_query | rewrite_plan | lsp_capabilities

What OKTIMAS does with it: Fast trigram-based code search engine.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 756, 'slug': 'sourcegraph/zoekt', 'name': 'Zoekt', 'license': 'Apache-2.0', 'domain': 'code-intel', 'summary': 'Fast trigram-based code search engine.', 'extra_ops': ['code_search'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_sourcegraph_zoekt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sourcegraph_zoekt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sourcegraph_zoekt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sourcegraph_zoekt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sourcegraph_zoekt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sourcegraph_zoekt_available",
    "sourcegraph_zoekt_get_info",
    "sourcegraph_zoekt_memory_add",
    "sourcegraph_zoekt_memory_search",
    "sourcegraph_zoekt_run",
]
