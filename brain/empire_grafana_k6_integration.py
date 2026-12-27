"""k6 integration for OKTIMAS (976/550) — load-testing.

Upstream : https://github.com/grafana/k6
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | load_plan | slo_load_check | scenario_plan

What OKTIMAS does with it: Scriptable load testing in JavaScript on a Go engine.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 976, 'slug': 'grafana/k6', 'name': 'k6', 'license': 'AGPL-3.0', 'domain': 'load-testing', 'summary': 'Scriptable load testing in JavaScript on a Go engine.', 'extra_ops': ['load_plan', 'slo_load_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE.md)'}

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


def is_grafana_k6_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def grafana_k6_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def grafana_k6_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def grafana_k6_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def grafana_k6_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_grafana_k6_available",
    "grafana_k6_get_info",
    "grafana_k6_memory_add",
    "grafana_k6_memory_search",
    "grafana_k6_run",
]
