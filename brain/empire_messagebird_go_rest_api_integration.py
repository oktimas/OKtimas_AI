"""go-rest-api integration for OKTIMAS (8561/550) — notification.

Upstream : https://github.com/messagebird/go-rest-api
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | channel_plan | notify_dedup_plan | escalation_plan | quiet_hours

What OKTIMAS does with it: go-rest-api (messagebird) — notification plan, template/transport check and send-volume budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8561, 'slug': 'messagebird/go-rest-api', 'name': 'go-rest-api', 'license': 'BSD-2-Clause', 'domain': 'notification', 'summary': 'go-rest-api (messagebird) — notification plan, template/transport check and send-volume budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE)'}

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


def is_messagebird_go_rest_api_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def messagebird_go_rest_api_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def messagebird_go_rest_api_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def messagebird_go_rest_api_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def messagebird_go_rest_api_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_messagebird_go_rest_api_available",
    "messagebird_go_rest_api_get_info",
    "messagebird_go_rest_api_memory_add",
    "messagebird_go_rest_api_memory_search",
    "messagebird_go_rest_api_run",
]
