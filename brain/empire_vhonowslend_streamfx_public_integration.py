"""StreamFX-Public integration for OKTIMAS (8583/550) — rtc-media.

Upstream : https://github.com/Vhonowslend/StreamFX-Public
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | rtc_plan | sfu_budget | rtc_codec_matrix

What OKTIMAS does with it: StreamFX-Public (Vhonowslend) — stream plan, codec/latency check and bandwidth budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8583, 'slug': 'Vhonowslend/StreamFX-Public', 'name': 'StreamFX-Public', 'license': 'GPL-2.0', 'domain': 'rtc-media', 'summary': 'StreamFX-Public (Vhonowslend) — stream plan, codec/latency check and bandwidth budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_vhonowslend_streamfx_public_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vhonowslend_streamfx_public_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vhonowslend_streamfx_public_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vhonowslend_streamfx_public_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vhonowslend_streamfx_public_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vhonowslend_streamfx_public_available",
    "vhonowslend_streamfx_public_get_info",
    "vhonowslend_streamfx_public_memory_add",
    "vhonowslend_streamfx_public_memory_search",
    "vhonowslend_streamfx_public_run",
]
