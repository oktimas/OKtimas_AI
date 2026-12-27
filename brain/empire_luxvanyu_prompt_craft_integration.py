"""Prompt Craft integration for OKTIMAS (4599/550) — prompt-optimization.

Upstream : https://github.com/Luxvanyu/prompt-craft
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 把「想画的东西」变成能出图的提示词：先定七维、再测参考图、写完过十四道关、出图量差值。反推一张参考图默认出 Layout（位置能写成数字，附 16px 框对齐与叠框核验），多格页与角色卡走 MOSS 分格页引擎，4:1 超长群像走双层嵌套（G103–G106）。含切块看图、二十问盲读、反推前测三件工具。规则来自 174 张出图实验 + 10958 条真实提示词，编号到 G106。MOSS / NAI / Anima / Krea 2，网页端手写同样适用。完整版 main +…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4599, 'slug': 'Luxvanyu/prompt-craft', 'name': 'Prompt Craft', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '把「想画的东西」变成能出图的提示词：先定七维、再测参考图、写完过十四道关、出图量差值。反推一张参考图默认出 Layout（位置能写成数字，附 16px 框对齐与叠框核验），多格页与角色卡走 MOSS 分格页引擎，4:1 超长群像走双层嵌套（G103–G106）。含切块看图、二十问盲读、反推前测三件工具。规则来自 174 张出图实验 + 10958 条真实提示词，编号到 G106。MOSS / NAI / Anima / Krea 2，网页端手写同样适用。完整版 main +…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_luxvanyu_prompt_craft_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def luxvanyu_prompt_craft_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def luxvanyu_prompt_craft_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def luxvanyu_prompt_craft_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def luxvanyu_prompt_craft_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_luxvanyu_prompt_craft_available",
    "luxvanyu_prompt_craft_get_info",
    "luxvanyu_prompt_craft_memory_add",
    "luxvanyu_prompt_craft_memory_search",
    "luxvanyu_prompt_craft_run",
]
