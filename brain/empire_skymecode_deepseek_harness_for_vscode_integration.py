"""DeepSeek Harness For Vscode integration for OKTIMAS (6329/550) — agent-architecture.

Upstream : https://github.com/skymecode/deepseek-harness-for-vscode
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: deepseek-harness for vscode .A native VS Code coding-agent extension for DeepSeek Harness. Streamlined workbench with session management, streaming Markdown, slash commands, plugin center, and zero-deployment runtime — no WebUI served, no…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6329, 'slug': 'skymecode/deepseek-harness-for-vscode', 'name': 'DeepSeek Harness For Vscode', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'deepseek-harness for vscode .A native VS Code coding-agent extension for DeepSeek Harness. Streamlined workbench with session management, streaming Markdown, slash commands, plugin center, and zero-deployment runtime — no WebUI served, no…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_skymecode_deepseek_harness_for_vscode_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def skymecode_deepseek_harness_for_vscode_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def skymecode_deepseek_harness_for_vscode_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def skymecode_deepseek_harness_for_vscode_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def skymecode_deepseek_harness_for_vscode_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_skymecode_deepseek_harness_for_vscode_available",
    "skymecode_deepseek_harness_for_vscode_get_info",
    "skymecode_deepseek_harness_for_vscode_memory_add",
    "skymecode_deepseek_harness_for_vscode_memory_search",
    "skymecode_deepseek_harness_for_vscode_run",
]
