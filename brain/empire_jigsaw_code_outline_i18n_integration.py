"""Jigsaw-Code/demo-outline integration for OKTIMAS (7030/550) — vpn-tunnel.

Upstream : https://github.com/Jigsaw-Code/outline-i18n
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | tunnel_plan | tunnel_check | tunnel_budget

What OKTIMAS does with it: Demo Outline (Jigsaw-Code) — tunnel/overlay plans, peer-config checks and throughput budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7030, 'slug': 'Jigsaw-Code/outline-i18n', 'name': 'Jigsaw-Code/demo-outline', 'license': 'Apache-2.0', 'domain': 'vpn-tunnel', 'summary': 'Demo Outline (Jigsaw-Code) — tunnel/overlay plans, peer-config checks and throughput budgets.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_jigsaw_code_outline_i18n_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jigsaw_code_outline_i18n_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jigsaw_code_outline_i18n_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jigsaw_code_outline_i18n_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jigsaw_code_outline_i18n_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jigsaw_code_outline_i18n_available",
    "jigsaw_code_outline_i18n_get_info",
    "jigsaw_code_outline_i18n_memory_add",
    "jigsaw_code_outline_i18n_memory_search",
    "jigsaw_code_outline_i18n_run",
]
