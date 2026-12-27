"""templates integration for OKTIMAS (6677/550) — home-automation.

Upstream : https://github.com/tasmota/templates
License  : EPL-2.0
Tier     : native-offline
Ops      : demo | device_map | home_scene_plan | event_budget

What OKTIMAS does with it: templates (tasmota) — automation plan, device mapping check and message budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6677, 'slug': 'tasmota/templates', 'name': 'templates', 'license': 'EPL-2.0', 'domain': 'home-automation', 'summary': 'templates (tasmota) — automation plan, device mapping check and message budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'EPL-2.0 (read from LICENSE.md)'}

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


def is_tasmota_templates_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tasmota_templates_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tasmota_templates_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tasmota_templates_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tasmota_templates_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tasmota_templates_available",
    "tasmota_templates_get_info",
    "tasmota_templates_memory_add",
    "tasmota_templates_memory_search",
    "tasmota_templates_run",
]
