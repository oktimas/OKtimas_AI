"""Detent UI integration for OKTIMAS (6229/550) — prompt-optimization.

Upstream : https://github.com/ds-spec/detent-ui
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: React components, blocks and templates for AI products: prompt box, model picker, voice note, agent diff review, charts and full agent screens. Installs with shadcn. Free and MIT, with Pro for more.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6229, 'slug': 'ds-spec/detent-ui', 'name': 'Detent UI', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'React components, blocks and templates for AI products: prompt box, model picker, voice note, agent diff review, charts and full agent screens. Installs with shadcn. Free and MIT, with Pro for more.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ds_spec_detent_ui_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ds_spec_detent_ui_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ds_spec_detent_ui_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ds_spec_detent_ui_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ds_spec_detent_ui_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ds_spec_detent_ui_available",
    "ds_spec_detent_ui_get_info",
    "ds_spec_detent_ui_memory_add",
    "ds_spec_detent_ui_memory_search",
    "ds_spec_detent_ui_run",
]
