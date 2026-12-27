"""securityonion integration for OKTIMAS (3407/550) — general.

Upstream : https://github.com/Security-Onion-Solutions/securityonion
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | compress

What OKTIMAS does with it: Security Onion is a free and open platform for threat hunting, enterprise security monitoring, and log management. It includes our own interfaces for alerting, dashboards, hunting, PCAP, detections, and case management. It also includes other tools such as osquery, CyberChef, Elasticsearch, Logstash

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3407, 'slug': 'Security-Onion-Solutions/securityonion', 'name': 'securityonion', 'license': 'unverified', 'domain': 'general', 'summary': 'Security Onion is a free and open platform for threat hunting, enterprise security monitoring, and log management. It includes our own interfaces for alerting, dashboards, hunting, PCAP, detections, and case management. It also includes other tools such as osquery, CyberChef, Elasticsearch, Logstash', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_security_onion_solutions_securityonion_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def security_onion_solutions_securityonion_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def security_onion_solutions_securityonion_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def security_onion_solutions_securityonion_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def security_onion_solutions_securityonion_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_security_onion_solutions_securityonion_available",
    "security_onion_solutions_securityonion_get_info",
    "security_onion_solutions_securityonion_memory_add",
    "security_onion_solutions_securityonion_memory_search",
    "security_onion_solutions_securityonion_run",
]
