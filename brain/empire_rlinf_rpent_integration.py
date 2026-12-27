"""RPent integration for OKTIMAS (297 · RLinf/RPent) — autonomy-stack.

Upstream : https://github.com/RLinf/RPent
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | drive_scenario | sensor_fusion_plan | flight_plan | geofence_check

What OKTIMAS does with it: RPent: Agentic Infrastructure for the Physical World — drive/flight scenarios, sensor fusion and geofence checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'RLinf/RPent', 'name': 'RPent', 'license': 'Apache-2.0', 'domain': 'autonomy-stack', 'summary': 'RPent: Agentic Infrastructure for the Physical World — drive/flight scenarios, sensor fusion and geofence checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 297, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/RLinf/RPent', 'stars': 1962, 'language': 'Python', 'size_kb': 13017, 'default_branch': 'main', 'pushed_at': '2026-12-18T16:11:00Z', 'archived': False, 'w2': True, 'num': 10625}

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


def is_rlinf_rpent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rlinf_rpent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rlinf_rpent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rlinf_rpent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rlinf_rpent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_rlinf_rpent_available", "rlinf_rpent_get_info",
    "rlinf_rpent_memory_add", "rlinf_rpent_memory_search", "rlinf_rpent_run",
]
