"""ArroyoSystems/demo integration for OKTIMAS (6969/550) — data-platform.

Upstream : https://github.com/ArroyoSystems/arroyo
License  : unverified
Tier     : native-offline
Ops      : demo | partition_plan | compaction_plan | table_design | query_cost

What OKTIMAS does with it: Demo (ArroyoSystems) — platform plans, table/config checks and capacity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6969, 'slug': 'ArroyoSystems/arroyo', 'name': 'ArroyoSystems/demo', 'license': 'unverified', 'domain': 'data-platform', 'summary': 'Demo (ArroyoSystems) — platform plans, table/config checks and capacity budgets.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_arroyosystems_arroyo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def arroyosystems_arroyo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def arroyosystems_arroyo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def arroyosystems_arroyo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def arroyosystems_arroyo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_arroyosystems_arroyo_available",
    "arroyosystems_arroyo_get_info",
    "arroyosystems_arroyo_memory_add",
    "arroyosystems_arroyo_memory_search",
    "arroyosystems_arroyo_run",
]
