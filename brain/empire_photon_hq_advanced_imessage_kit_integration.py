"""Advanced Imessage Kit integration for OKTIMAS (6467/550) — agent-architecture.

Upstream : https://github.com/photon-hq/advanced-imessage-kit
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: The Typescript SDK for Next Level iMessage Automation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6467, 'slug': 'photon-hq/advanced-imessage-kit', 'name': 'Advanced Imessage Kit', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': 'The Typescript SDK for Next Level iMessage Automation.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_photon_hq_advanced_imessage_kit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def photon_hq_advanced_imessage_kit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def photon_hq_advanced_imessage_kit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def photon_hq_advanced_imessage_kit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def photon_hq_advanced_imessage_kit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_photon_hq_advanced_imessage_kit_available",
    "photon_hq_advanced_imessage_kit_get_info",
    "photon_hq_advanced_imessage_kit_memory_add",
    "photon_hq_advanced_imessage_kit_memory_search",
    "photon_hq_advanced_imessage_kit_run",
]
