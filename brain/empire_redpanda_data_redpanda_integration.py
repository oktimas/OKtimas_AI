"""redpanda integration for OKTIMAS (3302/550) — messaging.

Upstream : https://github.com/redpanda-data/redpanda
License  : unverified
Tier     : native-offline
Ops      : demo | topology_plan | delivery_plan

What OKTIMAS does with it: Redpanda Kafka-compatible streaming platform in a single binary

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3302, 'slug': 'redpanda-data/redpanda', 'name': 'redpanda', 'license': 'unverified', 'domain': 'messaging', 'summary': 'Redpanda Kafka-compatible streaming platform in a single binary', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_redpanda_data_redpanda_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def redpanda_data_redpanda_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def redpanda_data_redpanda_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def redpanda_data_redpanda_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def redpanda_data_redpanda_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_redpanda_data_redpanda_available",
    "redpanda_data_redpanda_get_info",
    "redpanda_data_redpanda_memory_add",
    "redpanda_data_redpanda_memory_search",
    "redpanda_data_redpanda_run",
]
