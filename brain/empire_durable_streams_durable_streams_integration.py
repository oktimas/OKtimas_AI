"""Durable Streams integration for OKTIMAS (460 · durable-streams/durable-streams) — workflow-orchestration.

Upstream : https://github.com/durable-streams/durable-streams
License  : MIT
Tier     : native-offline
Ops      : demo | durable_exec_plan | saga_plan | signal_wait_plan | orchestration_check

What OKTIMAS does with it: The data primitive for the agent loop. — durable execution plans, saga and signal checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'durable-streams/durable-streams', 'name': 'Durable Streams', 'license': 'MIT', 'domain': 'workflow-orchestration', 'summary': 'The data primitive for the agent loop. — durable execution plans, saga and signal checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 460, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/durable-streams/durable-streams', 'stars': 1750, 'language': 'TypeScript', 'size_kb': 68261, 'default_branch': 'main', 'pushed_at': '2026-12-11T22:01:18Z', 'archived': False, 'w2': True, 'num': 10781}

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


def is_durable_streams_durable_streams_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def durable_streams_durable_streams_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def durable_streams_durable_streams_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def durable_streams_durable_streams_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def durable_streams_durable_streams_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_durable_streams_durable_streams_available", "durable_streams_durable_streams_get_info",
    "durable_streams_durable_streams_memory_add", "durable_streams_durable_streams_memory_search", "durable_streams_durable_streams_run",
]
