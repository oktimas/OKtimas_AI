"""Baresip integration for OKTIMAS (30 · baresip/baresip) — rtc-media.

Upstream : https://github.com/baresip/baresip
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | rtc_plan | sfu_budget | rtc_codec_matrix

What OKTIMAS does with it: Baresip is a modular SIP User-Agent with audio and video support — RTC plans, SFU budgets and codec matrices.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'baresip/baresip', 'name': 'Baresip', 'license': 'BSD-3-Clause', 'domain': 'rtc-media', 'summary': 'Baresip is a modular SIP User-Agent with audio and video support — RTC plans, SFU budgets and codec matrices.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License', 'link_status': 'ok', 'user_num': 30, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/baresip/baresip', 'stars': 2299, 'language': 'C', 'size_kb': 9617, 'default_branch': 'main', 'pushed_at': '2026-12-19T15:54:41Z', 'archived': False, 'w2': True, 'num': 10378}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_baresip_baresip_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def baresip_baresip_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def baresip_baresip_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def baresip_baresip_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def baresip_baresip_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_baresip_baresip_available", "baresip_baresip_get_info",
    "baresip_baresip_memory_add", "baresip_baresip_memory_search", "baresip_baresip_run",
]
