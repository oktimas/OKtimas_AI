"""olive integration for OKTIMAS (3645/550) — video-editing.

Upstream : https://github.com/olive-editor/olive
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | edit_plan | render_budget | timeline_check

What OKTIMAS does with it: Olive (olive-editor) — edit pipeline planning, render time/size budgets and timeline integrity checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3645, 'slug': 'olive-editor/olive', 'name': 'olive', 'license': 'GPL-3.0', 'domain': 'video-editing', 'summary': 'Olive (olive-editor) — edit pipeline planning, render time/size budgets and timeline integrity checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_olive_editor_olive_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def olive_editor_olive_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def olive_editor_olive_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def olive_editor_olive_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def olive_editor_olive_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_olive_editor_olive_available",
    "olive_editor_olive_get_info",
    "olive_editor_olive_memory_add",
    "olive_editor_olive_memory_search",
    "olive_editor_olive_run",
]
