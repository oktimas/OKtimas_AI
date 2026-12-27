"""Knowe Agent Groupchat integration for OKTIMAS (7007/550) — agent-architecture.

Upstream : https://github.com/HirezmingD/Knowe-agent-groupchat
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 友好易上手的轻办公AI智能体，采用类微信群组的交互与管理模式。 — An easy-to-use desktop office AI agent with a WhatsApp-groupchat-style conversational interface.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7007, 'slug': 'HirezmingD/Knowe-agent-groupchat', 'name': 'Knowe Agent Groupchat', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '友好易上手的轻办公AI智能体，采用类微信群组的交互与管理模式。 — An easy-to-use desktop office AI agent with a WhatsApp-groupchat-style conversational interface.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_hirezmingd_knowe_agent_groupchat_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hirezmingd_knowe_agent_groupchat_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hirezmingd_knowe_agent_groupchat_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hirezmingd_knowe_agent_groupchat_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hirezmingd_knowe_agent_groupchat_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hirezmingd_knowe_agent_groupchat_available",
    "hirezmingd_knowe_agent_groupchat_get_info",
    "hirezmingd_knowe_agent_groupchat_memory_add",
    "hirezmingd_knowe_agent_groupchat_memory_search",
    "hirezmingd_knowe_agent_groupchat_run",
]
