"""obs-backgroundremoval integration for OKTIMAS (8582/550) — rtc-media.

Upstream : https://github.com/royshil/obs-backgroundremoval
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | rtc_plan | sfu_budget | rtc_codec_matrix

What OKTIMAS does with it: obs-backgroundremoval (royshil) — stream plan, codec/latency check and bandwidth budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8582, 'slug': 'royshil/obs-backgroundremoval', 'name': 'obs-backgroundremoval', 'license': 'GPL-3.0', 'domain': 'rtc-media', 'summary': 'obs-backgroundremoval (royshil) — stream plan, codec/latency check and bandwidth budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_royshil_obs_backgroundremoval_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def royshil_obs_backgroundremoval_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def royshil_obs_backgroundremoval_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def royshil_obs_backgroundremoval_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def royshil_obs_backgroundremoval_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_royshil_obs_backgroundremoval_available",
    "royshil_obs_backgroundremoval_get_info",
    "royshil_obs_backgroundremoval_memory_add",
    "royshil_obs_backgroundremoval_memory_search",
    "royshil_obs_backgroundremoval_run",
]
