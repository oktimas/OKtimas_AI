"""tablewriter integration for OKTIMAS (8459/550) — go-ecosystem.

Upstream : https://github.com/olekukonko/tablewriter
License  : MIT
Tier     : native-offline
Ops      : demo | go_module_plan | go_service_check | go_binary_budget

What OKTIMAS does with it: tablewriter (olekukonko) — service plan, module/interface check and goroutine/memory budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8459, 'slug': 'olekukonko/tablewriter', 'name': 'tablewriter', 'license': 'MIT', 'domain': 'go-ecosystem', 'summary': 'tablewriter (olekukonko) — service plan, module/interface check and goroutine/memory budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_olekukonko_tablewriter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def olekukonko_tablewriter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def olekukonko_tablewriter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def olekukonko_tablewriter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def olekukonko_tablewriter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_olekukonko_tablewriter_available",
    "olekukonko_tablewriter_get_info",
    "olekukonko_tablewriter_memory_add",
    "olekukonko_tablewriter_memory_search",
    "olekukonko_tablewriter_run",
]
