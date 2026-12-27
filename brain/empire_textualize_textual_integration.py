"""Textual integration for OKTIMAS (1058/550) — config-cli.

Upstream : https://github.com/Textualize/textual
License  : MIT
Tier     : native-offline
Ops      : demo | tui_plan | config_resolve | cli_scaffold | log_plan

What OKTIMAS does with it: Terminal UI framework with widgets and CSS-like styling (Textual).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1058, 'slug': 'Textualize/textual', 'name': 'Textual', 'license': 'MIT', 'domain': 'config-cli', 'summary': 'Terminal UI framework with widgets and CSS-like styling (Textual).', 'extra_ops': ['tui_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_textualize_textual_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def textualize_textual_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def textualize_textual_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def textualize_textual_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def textualize_textual_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_textualize_textual_available",
    "textualize_textual_get_info",
    "textualize_textual_memory_add",
    "textualize_textual_memory_search",
    "textualize_textual_run",
]
