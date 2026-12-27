"""zigbee-herdsman-converters integration for OKTIMAS (6678/550) — home-automation.

Upstream : https://github.com/Koenkk/zigbee-herdsman-converters
License  : MIT
Tier     : native-offline
Ops      : demo | device_map | home_scene_plan | event_budget

What OKTIMAS does with it: zigbee-herdsman-converters (Koenkk) — automation plan, device mapping check and message budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6678, 'slug': 'Koenkk/zigbee-herdsman-converters', 'name': 'zigbee-herdsman-converters', 'license': 'MIT', 'domain': 'home-automation', 'summary': 'zigbee-herdsman-converters (Koenkk) — automation plan, device mapping check and message budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_koenkk_zigbee_herdsman_converters_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def koenkk_zigbee_herdsman_converters_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def koenkk_zigbee_herdsman_converters_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def koenkk_zigbee_herdsman_converters_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def koenkk_zigbee_herdsman_converters_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_koenkk_zigbee_herdsman_converters_available",
    "koenkk_zigbee_herdsman_converters_get_info",
    "koenkk_zigbee_herdsman_converters_memory_add",
    "koenkk_zigbee_herdsman_converters_memory_search",
    "koenkk_zigbee_herdsman_converters_run",
]
