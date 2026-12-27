"""Py GPT integration for OKTIMAS (204 · szczyglis-dev/py-gpt) — agent-sdk.

Upstream : https://github.com/szczyglis-dev/py-gpt
License  : MIT
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: Desktop AI Assistant powered by GPT, Gemini, Claude, Grok, Ollama, DeepSeek, Perplexity, and more - chat, agents, tools, MCP, plugins, RAG, vision, voice, image and video generation,… — agent spec, tool schema and handoff planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'szczyglis-dev/py-gpt', 'name': 'Py GPT', 'license': 'MIT', 'domain': 'agent-sdk', 'summary': 'Desktop AI Assistant powered by GPT, Gemini, Claude, Grok, Ollama, DeepSeek, Perplexity, and more - chat, agents, tools, MCP, plugins, RAG, vision, voice, image and video generation,… — agent spec, tool schema and handoff planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 204, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/szczyglis-dev/py-gpt', 'stars': 2067, 'language': 'Python', 'size_kb': 118016, 'default_branch': 'master', 'pushed_at': '2026-10-06T02:37:46Z', 'archived': False, 'w2': True, 'num': 10536}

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


def is_szczyglis_dev_py_gpt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def szczyglis_dev_py_gpt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def szczyglis_dev_py_gpt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def szczyglis_dev_py_gpt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def szczyglis_dev_py_gpt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_szczyglis_dev_py_gpt_available", "szczyglis_dev_py_gpt_get_info",
    "szczyglis_dev_py_gpt_memory_add", "szczyglis_dev_py_gpt_memory_search", "szczyglis_dev_py_gpt_run",
]
