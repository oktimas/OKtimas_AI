"""React Day Picker Utils integration for OKTIMAS (7167/550) — datetime.

Upstream : https://github.com/gpbl/react-day-picker-utils
License  : unverified
Tier     : native-offline
Ops      : demo | time_plan | tz_check | duration_budget

What OKTIMAS does with it: React Day Picker Utils (gpbl) — timezone/duration planning and calendar budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7167, 'slug': 'gpbl/react-day-picker-utils', 'name': 'React Day Picker Utils', 'license': 'unverified', 'domain': 'datetime', 'summary': 'React Day Picker Utils (gpbl) — timezone/duration planning and calendar budgets.', 'link_status': 'missing', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_gpbl_react_day_picker_utils_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gpbl_react_day_picker_utils_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gpbl_react_day_picker_utils_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gpbl_react_day_picker_utils_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gpbl_react_day_picker_utils_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gpbl_react_day_picker_utils_available",
    "gpbl_react_day_picker_utils_get_info",
    "gpbl_react_day_picker_utils_memory_add",
    "gpbl_react_day_picker_utils_memory_search",
    "gpbl_react_day_picker_utils_run",
]
