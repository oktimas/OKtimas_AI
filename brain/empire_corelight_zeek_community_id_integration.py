"""corelight/zeek-community-id integration for OKTIMAS (8769/550) — nsm-ids.

Upstream : https://github.com/corelight/zeek-community-id
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | nsm_rule_plan | nsm_rule_check | nsm_pcap_budget | nsm_sensor_matrix

What OKTIMAS does with it: Zeek community-id (corelight) — packet-level intrusion detection plans, rule-set checks and pcap ingest budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8769, 'slug': 'corelight/zeek-community-id', 'name': 'corelight/zeek-community-id', 'license': 'BSD-3-Clause', 'domain': 'nsm-ids', 'summary': 'Zeek community-id (corelight) — packet-level intrusion detection plans, rule-set checks and pcap ingest budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from COPYING)'}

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


def is_corelight_zeek_community_id_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def corelight_zeek_community_id_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def corelight_zeek_community_id_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def corelight_zeek_community_id_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def corelight_zeek_community_id_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_corelight_zeek_community_id_available",
    "corelight_zeek_community_id_get_info",
    "corelight_zeek_community_id_memory_add",
    "corelight_zeek_community_id_memory_search",
    "corelight_zeek_community_id_run",
]
