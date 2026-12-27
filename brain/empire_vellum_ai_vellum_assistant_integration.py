"""vellum-assistant integration for OKTIMAS (172/309) — benchmark.

Upstream : https://github.com/vellum-ai/vellum-assistant
License  : MIT
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Vellum-assistant (vellum-ai) — evaluation plans, harness checks and scoring budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'vellum-ai/vellum-assistant', 'name': 'vellum-assistant', 'license': 'MIT', 'domain': 'benchmark', 'summary': 'Vellum-assistant (vellum-ai) — evaluation plans, harness checks and scoring budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 172, 'list_id': '650b', 'source': 'user list 650b (2026-12-10)', 'flag': '', 'num': 5119, 'url': 'https://github.com/vellum-ai/vellum-assistant'}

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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_vellum_ai_vellum_assistant_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vellum_ai_vellum_assistant_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vellum_ai_vellum_assistant_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vellum_ai_vellum_assistant_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vellum_ai_vellum_assistant_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_vellum_ai_vellum_assistant_available", "vellum_ai_vellum_assistant_get_info",
    "vellum_ai_vellum_assistant_memory_add", "vellum_ai_vellum_assistant_memory_search", "vellum_ai_vellum_assistant_run",
]
