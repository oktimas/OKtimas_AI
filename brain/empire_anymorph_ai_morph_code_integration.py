"""Morph Code integration for OKTIMAS (2924/550) — desktop-app.

Upstream : https://github.com/anymorph-ai/morph-code
License  : MIT
Tier     : native-offline
Ops      : demo | desktop_plan | bundle_plan | sign_plan | runtime_budget

What OKTIMAS does with it: Native macOS SwiftUI and Go coding agent studio with live web preview, Git worktrees and terminal.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2924, 'slug': 'anymorph-ai/morph-code', 'name': 'Morph Code', 'license': 'MIT', 'domain': 'desktop-app', 'summary': 'Native macOS SwiftUI and Go coding agent studio with live web preview, Git worktrees and terminal.', 'extra_ops': ['desktop_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_anymorph_ai_morph_code_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def anymorph_ai_morph_code_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def anymorph_ai_morph_code_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def anymorph_ai_morph_code_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def anymorph_ai_morph_code_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_anymorph_ai_morph_code_available",
    "anymorph_ai_morph_code_get_info",
    "anymorph_ai_morph_code_memory_add",
    "anymorph_ai_morph_code_memory_search",
    "anymorph_ai_morph_code_run",
]
