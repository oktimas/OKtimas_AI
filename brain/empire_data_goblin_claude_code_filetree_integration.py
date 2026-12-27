"""Claude Code Filetree integration for OKTIMAS (12013/550) — agent-architecture.

Upstream : https://github.com/data-goblin/claude-code-filetree
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: IDE-style file tree for Claude Code: a live pane that shows which files Claude reads and edits, with git status, diffs, content search, file previews and guarded paths, in the terminal and the Claude Desktop app.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12013, 'slug': 'data-goblin/claude-code-filetree', 'name': 'Claude Code Filetree', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'IDE-style file tree for Claude Code: a live pane that shows which files Claude reads and edits, with git status, diffs, content search, file previews and guarded paths, in the terminal and the Claude Desktop app.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_data_goblin_claude_code_filetree_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def data_goblin_claude_code_filetree_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def data_goblin_claude_code_filetree_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def data_goblin_claude_code_filetree_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def data_goblin_claude_code_filetree_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_data_goblin_claude_code_filetree_available",
    "data_goblin_claude_code_filetree_get_info",
    "data_goblin_claude_code_filetree_memory_add",
    "data_goblin_claude_code_filetree_memory_search",
    "data_goblin_claude_code_filetree_run",
]
