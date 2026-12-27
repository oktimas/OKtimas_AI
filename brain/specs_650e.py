"""Curated specs for Hassan's tenth list (650e) — the 5 verified-new repos.

Verification first (scripts/audit_list_repos.py + GitHub API / git ls-remote):
    list rows          650
    exist on GitHub     48
    already integrated  43   (earlier waves / other sessions)
    NEW to integrate     5   <-- this file
    NOT FOUND          602   reported honestly, never integrated blindly

Several of the 602 are wishlist/demo names that were never real repositories
(e.g. `django/demo-shop`, `medusajs/demo-custom`).  Integrating those would be
completion-theatre, so they are recorded as missing instead.

Domains are all pre-existing vocabulary (agent-sdk, ml-framework): this list adds
capabilities, not new categories.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    2: ("Agent Protocol", "agent-sdk",
        "The AI Engineer Foundation's REST/WebSocket protocol so different agent "
        "frameworks can expose the same task/step interface.",
        ["agent_spec", "tool_schema"]),
    4: ("Superagent", "agent-sdk",
        "Open-source framework for deploying LangChain/LangGraph agents as an API "
        "with tool auth and run history.",
        ["agent_spec", "agent_cost_plan"]),
    5: ("LoopGPT", "agent-sdk",
        "Modular, re-implementable autonomous agent loop with pluggable memory and "
        "tools.",
        ["agent_spec", "handoff_plan"]),
    39: ("Lightning Bolts", "ml-framework",
        "Deep-learning research components (callbacks, datasets, transforms) for "
        "PyTorch Lightning.",
        ["ml_plan", "ml_config_check"]),
    64: ("Bedrock Claude Chat", "agent-sdk",
        "AWS sample chat application for Amazon Bedrock with RAG, agents and "
        "guardrails.",
        ["agent_spec", "agent_cost_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (15,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {15: (1, 650)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def curated_slugs() -> List[str]:
    from brain import user_batch_650e as ub
    by_num = ub.by_num()
    return [by_num[n]["slug"] for n in sorted(BATCH_SPECS) if n in by_num]


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows",
           "covered_numbers", "curated_slugs"]
