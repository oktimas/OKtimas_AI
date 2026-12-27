"""ranger integration for OKTIMAS (8512/550) — config-cli.

Upstream : https://github.com/ranger/ranger
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | config_resolve | cli_scaffold | log_plan | tui_plan

What OKTIMAS does with it: ranger (ranger) — CLI/workflow plan, flag/config check and invocation budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8512, 'slug': 'ranger/ranger', 'name': 'ranger', 'license': 'GPL-3.0', 'domain': 'config-cli', 'summary': 'ranger (ranger) — CLI/workflow plan, flag/config check and invocation budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_ranger_ranger_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ranger_ranger_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ranger_ranger_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ranger_ranger_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ranger_ranger_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ranger_ranger_available",
    "ranger_ranger_get_info",
    "ranger_ranger_memory_add",
    "ranger_ranger_memory_search",
    "ranger_ranger_run",
]
