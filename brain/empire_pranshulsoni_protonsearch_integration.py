"""Protonsearch integration for OKTIMAS (6235/550) — agent-architecture.

Upstream : https://github.com/PranshulSoni/protonsearch
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Free, open-source search launcher for Windows. Press Alt+Space to find files, apps, and the words inside documents, PDFs and screenshots in under a millisecond. Clipboard and browser history, plugins and optional AI agents. Everything…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6235, 'slug': 'PranshulSoni/protonsearch', 'name': 'Protonsearch', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Free, open-source search launcher for Windows. Press Alt+Space to find files, apps, and the words inside documents, PDFs and screenshots in under a millisecond. Clipboard and browser history, plugins and optional AI agents. Everything…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_pranshulsoni_protonsearch_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pranshulsoni_protonsearch_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pranshulsoni_protonsearch_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pranshulsoni_protonsearch_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pranshulsoni_protonsearch_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pranshulsoni_protonsearch_available",
    "pranshulsoni_protonsearch_get_info",
    "pranshulsoni_protonsearch_memory_add",
    "pranshulsoni_protonsearch_memory_search",
    "pranshulsoni_protonsearch_run",
]
