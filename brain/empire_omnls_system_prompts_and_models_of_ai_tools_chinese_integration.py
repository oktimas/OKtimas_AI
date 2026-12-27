"""System Prompts And Models Of AI Tools Chinese integration for OKTIMAS (3689/550) — prompt-optimization.

Upstream : https://github.com/Omnls/system-prompts-and-models-of-ai-tools-chinese
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: AI编程工具中文提示词合集，包含Cursor、Antigravity、VSCode Agent等多种AI编程工具的提示词，为中文开发者提供AI辅助编程参考资源。持续更新中文编程Rules和最新AI编程提示词。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3689, 'slug': 'Omnls/system-prompts-and-models-of-ai-tools-chinese', 'name': 'System Prompts And Models Of AI Tools Chinese', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'AI编程工具中文提示词合集，包含Cursor、Antigravity、VSCode Agent等多种AI编程工具的提示词，为中文开发者提供AI辅助编程参考资源。持续更新中文编程Rules和最新AI编程提示词。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_omnls_system_prompts_and_models_of_ai_tools_chinese_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def omnls_system_prompts_and_models_of_ai_tools_chinese_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def omnls_system_prompts_and_models_of_ai_tools_chinese_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def omnls_system_prompts_and_models_of_ai_tools_chinese_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def omnls_system_prompts_and_models_of_ai_tools_chinese_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_omnls_system_prompts_and_models_of_ai_tools_chinese_available",
    "omnls_system_prompts_and_models_of_ai_tools_chinese_get_info",
    "omnls_system_prompts_and_models_of_ai_tools_chinese_memory_add",
    "omnls_system_prompts_and_models_of_ai_tools_chinese_memory_search",
    "omnls_system_prompts_and_models_of_ai_tools_chinese_run",
]
