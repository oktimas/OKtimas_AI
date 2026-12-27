"""zulip-mobile integration for OKTIMAS (8311/550) — chat-fediverse.

Upstream : https://github.com/zulip/zulip-mobile
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | fedi_plan | fedi_protocol_check | fedi_budget

What OKTIMAS does with it: zulip-mobile (zulip) — room/space topology, federation check and retention policy.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8311, 'slug': 'zulip/zulip-mobile', 'name': 'zulip-mobile', 'license': 'Apache-2.0', 'domain': 'chat-fediverse', 'summary': 'zulip-mobile (zulip) — room/space topology, federation check and retention policy.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_zulip_zulip_mobile_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zulip_zulip_mobile_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zulip_zulip_mobile_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zulip_zulip_mobile_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zulip_zulip_mobile_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zulip_zulip_mobile_available",
    "zulip_zulip_mobile_get_info",
    "zulip_zulip_mobile_memory_add",
    "zulip_zulip_mobile_memory_search",
    "zulip_zulip_mobile_run",
]
