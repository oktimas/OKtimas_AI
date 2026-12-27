"""Claude Code Deep Research Main integration for OKTIMAS (9529/550) — prompt-optimization.

Upstream : https://github.com/liangdabiao/Claude-Code-Deep-Research-main
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 利用claude code agent框架一步一步实现deep research！很强大很简单的skills。我一步一步介绍实现deep research，因为deep research就是agent框架第一应用，对比一下各个框架实现这个deep research，就知道哪个框架才是真厉害。简化版：https://github.com/liangdabiao/deep-research-agent-skill.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9529, 'slug': 'liangdabiao/Claude-Code-Deep-Research-main', 'name': 'Claude Code Deep Research Main', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': '利用claude code agent框架一步一步实现deep research！很强大很简单的skills。我一步一步介绍实现deep research，因为deep research就是agent框架第一应用，对比一下各个框架实现这个deep research，就知道哪个框架才是真厉害。简化版：https://github.com/liangdabiao/deep-research-agent-skill.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_liangdabiao_claude_code_deep_research_main_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liangdabiao_claude_code_deep_research_main_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liangdabiao_claude_code_deep_research_main_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liangdabiao_claude_code_deep_research_main_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liangdabiao_claude_code_deep_research_main_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liangdabiao_claude_code_deep_research_main_available",
    "liangdabiao_claude_code_deep_research_main_get_info",
    "liangdabiao_claude_code_deep_research_main_memory_add",
    "liangdabiao_claude_code_deep_research_main_memory_search",
    "liangdabiao_claude_code_deep_research_main_run",
]
