"""leptos integration for OKTIMAS (3105/550) — config-cli.

Upstream : https://github.com/leptos-rs/leptos
License  : MIT
Tier     : native-offline
Ops      : demo | config_resolve | cli_scaffold | log_plan | tui_plan

What OKTIMAS does with it: Leptos Rust full-stack web framework.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3105, 'slug': 'leptos-rs/leptos', 'name': 'leptos', 'license': 'MIT', 'domain': 'config-cli', 'summary': 'Leptos Rust full-stack web framework.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_leptos_rs_leptos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def leptos_rs_leptos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def leptos_rs_leptos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def leptos_rs_leptos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def leptos_rs_leptos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_leptos_rs_leptos_available",
    "leptos_rs_leptos_get_info",
    "leptos_rs_leptos_memory_add",
    "leptos_rs_leptos_memory_search",
    "leptos_rs_leptos_run",
]
