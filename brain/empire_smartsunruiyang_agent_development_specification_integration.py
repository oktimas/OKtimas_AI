"""Agent Development Specification integration for OKTIMAS (7512/550) — agent-architecture.

Upstream : https://github.com/SmartSunruiyang/Agent-development-specification
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 一个通用、不绑定技术栈的 Claude Code 技能：在写第一行代码之前，先为项目铺好 Agent 规则、文档与架构，并在项目演进中持续把它们当作"源真相"。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7512, 'slug': 'SmartSunruiyang/Agent-development-specification', 'name': 'Agent Development Specification', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '一个通用、不绑定技术栈的 Claude Code 技能：在写第一行代码之前，先为项目铺好 Agent 规则、文档与架构，并在项目演进中持续把它们当作"源真相"。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_smartsunruiyang_agent_development_specification_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def smartsunruiyang_agent_development_specification_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def smartsunruiyang_agent_development_specification_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def smartsunruiyang_agent_development_specification_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def smartsunruiyang_agent_development_specification_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_smartsunruiyang_agent_development_specification_available",
    "smartsunruiyang_agent_development_specification_get_info",
    "smartsunruiyang_agent_development_specification_memory_add",
    "smartsunruiyang_agent_development_specification_memory_search",
    "smartsunruiyang_agent_development_specification_run",
]
