"""plivo/demo-voice integration for OKTIMAS (7015/550) — rtc-media.

Upstream : https://github.com/plivo/voicechat
License  : MIT
Tier     : native-offline
Ops      : demo | rtc_plan | sfu_budget | rtc_codec_matrix

What OKTIMAS does with it: Demo Voice (plivo) — realtime media plans, codec/SFU checks and bandwidth budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7015, 'slug': 'plivo/voicechat', 'name': 'plivo/demo-voice', 'license': 'MIT', 'domain': 'rtc-media', 'summary': 'Demo Voice (plivo) — realtime media plans, codec/SFU checks and bandwidth budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENCE)'}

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


def is_plivo_voicechat_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def plivo_voicechat_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def plivo_voicechat_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def plivo_voicechat_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def plivo_voicechat_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_plivo_voicechat_available",
    "plivo_voicechat_get_info",
    "plivo_voicechat_memory_add",
    "plivo_voicechat_memory_search",
    "plivo_voicechat_run",
]
