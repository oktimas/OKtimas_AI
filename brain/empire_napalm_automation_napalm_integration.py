"""napalm integration for OKTIMAS (8542/550) — network-ops.

Upstream : https://github.com/napalm-automation/napalm
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | capture_plan | throughput_plan | path_analysis

What OKTIMAS does with it: napalm (napalm-automation) — capture/probe plan, protocol check and packet/throughput budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8542, 'slug': 'napalm-automation/napalm', 'name': 'napalm', 'license': 'Apache-2.0', 'domain': 'network-ops', 'summary': 'napalm (napalm-automation) — capture/probe plan, protocol check and packet/throughput budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_napalm_automation_napalm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def napalm_automation_napalm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def napalm_automation_napalm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def napalm_automation_napalm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def napalm_automation_napalm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_napalm_automation_napalm_available",
    "napalm_automation_napalm_get_info",
    "napalm_automation_napalm_memory_add",
    "napalm_automation_napalm_memory_search",
    "napalm_automation_napalm_run",
]
