"""Astrbot Plugin Proactive Chat integration for OKTIMAS (12073/550) — prompt-optimization.

Upstream : https://github.com/Pancakes-Labs/astrbot_plugin_proactive_chat
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 一个能让 Bot 在私聊和群聊中发起主动消息的插件，拥有上下文感知、持久化数据、动态情绪、免打扰时段和 TTS 集成。还有独立 WebUI，可进行个性化配置。 An AstrBot plugin that enables Bot to send proactive messages in private and group chats, featuring context awareness, persistent data, dynamic emotions…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12073, 'slug': 'Pancakes-Labs/astrbot_plugin_proactive_chat', 'name': 'Astrbot Plugin Proactive Chat', 'license': 'AGPL-3.0', 'domain': 'prompt-optimization', 'summary': '一个能让 Bot 在私聊和群聊中发起主动消息的插件，拥有上下文感知、持久化数据、动态情绪、免打扰时段和 TTS 集成。还有独立 WebUI，可进行个性化配置。 An AstrBot plugin that enables Bot to send proactive messages in private and group chats, featuring context awareness, persistent data, dynamic emotions…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_pancakes_labs_astrbot_plugin_proactive_chat_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pancakes_labs_astrbot_plugin_proactive_chat_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pancakes_labs_astrbot_plugin_proactive_chat_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pancakes_labs_astrbot_plugin_proactive_chat_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pancakes_labs_astrbot_plugin_proactive_chat_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pancakes_labs_astrbot_plugin_proactive_chat_available",
    "pancakes_labs_astrbot_plugin_proactive_chat_get_info",
    "pancakes_labs_astrbot_plugin_proactive_chat_memory_add",
    "pancakes_labs_astrbot_plugin_proactive_chat_memory_search",
    "pancakes_labs_astrbot_plugin_proactive_chat_run",
]
