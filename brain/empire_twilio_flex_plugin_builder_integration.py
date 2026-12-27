"""flex-plugin-builder integration for OKTIMAS (8201/550) — messaging.

Upstream : https://github.com/twilio/flex-plugin-builder
License  : MIT
Tier     : native-offline
Ops      : demo | topology_plan | delivery_plan

What OKTIMAS does with it: flex-plugin-builder (twilio) — topology plan, delivery-guarantee check and channel matrix.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8201, 'slug': 'twilio/flex-plugin-builder', 'name': 'flex-plugin-builder', 'license': 'MIT', 'domain': 'messaging', 'summary': 'flex-plugin-builder (twilio) — topology plan, delivery-guarantee check and channel matrix.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_twilio_flex_plugin_builder_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def twilio_flex_plugin_builder_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def twilio_flex_plugin_builder_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def twilio_flex_plugin_builder_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def twilio_flex_plugin_builder_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_twilio_flex_plugin_builder_available",
    "twilio_flex_plugin_builder_get_info",
    "twilio_flex_plugin_builder_memory_add",
    "twilio_flex_plugin_builder_memory_search",
    "twilio_flex_plugin_builder_run",
]
