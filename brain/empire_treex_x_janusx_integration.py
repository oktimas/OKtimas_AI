"""JanusX integration for OKTIMAS (6652/550) — agent-architecture.

Upstream : https://github.com/TreeX-X/JanusX
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: JanusX — open-source AI-coding workspace: worktree parallel dev, split terminals for Claude/Codex/OpenCode/Pi, checkpoints with diff-restore, Blueprint+Island. Second test Oct 20 in progress (not v1.0) | 开源AI编程桌面：多分支并行、分屏终端、还原点、蓝图，10.20二测中.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6652, 'slug': 'TreeX-X/JanusX', 'name': 'JanusX', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'JanusX — open-source AI-coding workspace: worktree parallel dev, split terminals for Claude/Codex/OpenCode/Pi, checkpoints with diff-restore, Blueprint+Island. Second test Oct 20 in progress (not v1.0) | 开源AI编程桌面：多分支并行、分屏终端、还原点、蓝图，10.20二测中.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_treex_x_janusx_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def treex_x_janusx_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def treex_x_janusx_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def treex_x_janusx_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def treex_x_janusx_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_treex_x_janusx_available",
    "treex_x_janusx_get_info",
    "treex_x_janusx_memory_add",
    "treex_x_janusx_memory_search",
    "treex_x_janusx_run",
]
