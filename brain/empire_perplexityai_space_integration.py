"""SPACE integration for OKTIMAS (108 · perplexityai/SPACE) — sandbox-runtime.

Upstream : https://github.com/perplexityai/SPACE
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sandbox_plan | isolation_check | exec_plan | mount_policy | egress_policy

What OKTIMAS does with it: Sandboxed Platform for Agentic Code Execution: pluggable-runtime sandboxes for running agent and user code in isolation. — sandbox isolation plans, egress checks and execution budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'perplexityai/SPACE', 'name': 'SPACE', 'license': 'Apache-2.0', 'domain': 'sandbox-runtime', 'summary': 'Sandboxed Platform for Agentic Code Execution: pluggable-runtime sandboxes for running agent and user code in isolation. — sandbox isolation plans, egress checks and execution budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 108, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/perplexityai/SPACE', 'stars': 2197, 'language': 'Rust', 'size_kb': 223444, 'default_branch': 'main', 'pushed_at': '2026-12-20T12:52:52Z', 'archived': False, 'w2': True, 'num': 10449}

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


def is_perplexityai_space_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def perplexityai_space_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def perplexityai_space_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def perplexityai_space_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def perplexityai_space_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_perplexityai_space_available", "perplexityai_space_get_info",
    "perplexityai_space_memory_add", "perplexityai_space_memory_search", "perplexityai_space_run",
]
