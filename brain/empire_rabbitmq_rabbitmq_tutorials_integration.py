"""rabbitmq-tutorials integration for OKTIMAS (8139/550) — task-queue.

Upstream : https://github.com/rabbitmq/rabbitmq-tutorials
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | task_queue_plan | queue_check | backlog_budget

What OKTIMAS does with it: rabbitmq-tutorials (rabbitmq) — queue plan, worker sizing and retry policy.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8139, 'slug': 'rabbitmq/rabbitmq-tutorials', 'name': 'rabbitmq-tutorials', 'license': 'Apache-2.0', 'domain': 'task-queue', 'summary': 'rabbitmq-tutorials (rabbitmq) — queue plan, worker sizing and retry policy.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_rabbitmq_rabbitmq_tutorials_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rabbitmq_rabbitmq_tutorials_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rabbitmq_rabbitmq_tutorials_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rabbitmq_rabbitmq_tutorials_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rabbitmq_rabbitmq_tutorials_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rabbitmq_rabbitmq_tutorials_available",
    "rabbitmq_rabbitmq_tutorials_get_info",
    "rabbitmq_rabbitmq_tutorials_memory_add",
    "rabbitmq_rabbitmq_tutorials_memory_search",
    "rabbitmq_rabbitmq_tutorials_run",
]
