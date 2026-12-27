"""cal.diy integration for OKTIMAS (6281/550) — scheduling.

Upstream : https://github.com/calcom/cal.diy
License  : MIT
Tier     : native-offline
Ops      : demo | cron_check | schedule_plan | queue_plan | retry_policy

What OKTIMAS does with it: cal.diy (calcom) — schedule/cron plan, queue sizing and retry policy.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6281, 'slug': 'calcom/cal.diy', 'name': 'cal.diy', 'license': 'MIT', 'domain': 'scheduling', 'summary': 'cal.diy (calcom) — schedule/cron plan, queue sizing and retry policy.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_calcom_cal_diy_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def calcom_cal_diy_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def calcom_cal_diy_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def calcom_cal_diy_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def calcom_cal_diy_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_calcom_cal_diy_available",
    "calcom_cal_diy_get_info",
    "calcom_cal_diy_memory_add",
    "calcom_cal_diy_memory_search",
    "calcom_cal_diy_run",
]
