"""Advanced Agents Layer — Storm/DeepResearch/Composio/OpenAI-Agents patterns.

Feature sources adopted (patterns, house impl):
    - stanford-oval/storm (multi-perspective research: expert personas)
    - Alibaba-NLP/DeepResearch, langchain-ai/open_deep_research
      (iterative deep-dive loops)
    - ComposioHQ/composio (tool hub: actions catalog across apps)
    - openai/openai-agents-python (agents with guardrails + handoffs)

Commands:
    storm <topic>                 — multi-perspective questions+answers
    deepdive <topic> [rounds]     — iterative research loop (converging)
    tools list [query]            — composio-style action catalog
    agents registry               — OpenAI-agents style agent registry
"""

from __future__ import annotations

import json
import os
import re

STATE_FILE = os.path.join(os.path.dirname(__file__), "advanced_agents.json")

PERSPECTIVES = [
    ("Optimist", "benefits, opportunities, growth potential"),
    ("Skeptic", "risks, criticisms, failure modes"),
    ("Historian", "prior art, precedents, what happened before"),
    ("Pragmatist", "practical steps, costs, implementation reality"),
]

# Composio-style tool catalog (house actions — real OKTIMAS tools)
TOOL_CATALOG = {
    "github": ["repo_search", "issue_create", "pr_review"],
    "slack": ["message_send", "channel_history"],
    "gmail": ["email_send", "email_search"],
    "sheets": ["row_append", "sheet_read"],
    "notion": ["page_create", "page_search"],
    "calendar": ["event_create", "event_list"],
}


# ---------------------------------------------------------------
# STORM — multi-perspective research
# ---------------------------------------------------------------
def storm(topic: str) -> str:
    """Expert personas se alag-alag sawal + jawab (LLM/fallback)."""
    topic = str(topic or "").strip()
    if len(topic) < 4:
        return "❌ Topic do — 'storm EV battery recycling'"
    lines = [f"⛈ STORM — multi-perspective research: '{topic[:70]}'"]
    for persona, focus in PERSPECTIVES:
        q = _llm_question(topic, persona, focus)
        q = q or f"As a {persona}: what {focus} of {topic}?"
        a = _llm_answer(topic, persona, q)
        a = a or (f"[{persona} view] {focus.capitalize()} — "
                  "verify with sources (deepresearch gather).")
        lines.append(f"\n  🎭 {persona}: {q[:100]}")
        lines.append(f"     {a[:220]}")
    lines.append("\n   Sources: deepresearch gather " + topic)
    return "\n".join(lines)


def _llm_question(topic: str, persona: str, focus: str):
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    try:
        raw = universal_llm.ask(
            f"As a {persona} ({focus}), what is THE key research question "
            f"about '{topic}'? Reply ONLY the question.")
        raw = str(raw or "").strip()
        return raw[:200] if raw else None
    except Exception:
        return None


def _llm_answer(topic: str, persona: str, question: str):
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    try:
        raw = universal_llm.ask(
            f"Answer as a {persona}, <=80 words, no fluff:\n{question}")
        raw = str(raw or "").strip()
        return raw[:400] if raw else None
    except Exception:
        return None


# ---------------------------------------------------------------
# DEEPDIVE — iterative converging research
# ---------------------------------------------------------------
def deepdive(topic: str, rounds: int = 2) -> str:
    """Round 1: broad → Round 2: gaps fill (open_deep_research loop)."""
    topic = str(topic or "").strip()
    if len(topic) < 4:
        return "❌ Topic do — 'deepdive fusion energy 2'"
    rounds = max(1, min(int(rounds or 2), 3))
    lines = [f"🌀 DEEPDIVE '{topic[:70]}' — {rounds} rounds:"]
    findings = []
    for r in range(1, rounds + 1):
        focus = ("broad landscape" if r == 1
                 else f"round-{r}: gaps from previous round")
        summary = _llm_answer(topic, f"researcher round-{r}",
                              f"{focus} of {topic}")
        summary = summary or f"[round {r}] {focus} — needs source pull."
        findings.append(summary)
        lines.append(f"  🔄 Round {r} ({focus}): {summary[:180]}")
    lines.append(f"\n   Total findings: {len(findings)} — "
                 "verify: truth check <claim>")
    return "\n".join(lines)


# ---------------------------------------------------------------
# COMPOSIO — tool hub
# ---------------------------------------------------------------
def tools_list(query: str = "") -> str:
    q = str(query or "").strip().casefold()
    if not q:
        total = sum(len(v) for v in TOOL_CATALOG.values())
        lines = [f"🧰 TOOL HUB — {len(TOOL_CATALOG)} apps, "
                 f"{total} actions:"]
        for app, actions in sorted(TOOL_CATALOG.items()):
            lines.append(f"  {app}: {', '.join(actions)}")
        lines.append("   Filter: tools list github")
        return "\n".join(lines)
    hits = {app: [a for a in acts if q in a or q in app]
            for app, acts in TOOL_CATALOG.items()}
    hits = {a: acts for a, acts in hits.items() if acts}
    if not hits:
        return f"❌ '{query}' se koi tool match nahi."
    lines = [f"🧰 '{query}' matches:"]
    for app, acts in hits.items():
        lines.append(f"  {app}: {', '.join(acts)}")
    return "\n".join(lines)


# ---------------------------------------------------------------
# OPENAI-AGENTS — registry with guardrails
# ---------------------------------------------------------------
AGENT_REGISTRY = {
    "researcher": {"tools": ["search_google", "wikipedia", "academic"],
                   "guardrail": "read-only, cite sources"},
    "coder": {"tools": ["aider apply", "hands run", "sandbox run"],
              "guardrail": "dry-run first, edits gated"},
    "browser": {"tools": ["browser map", "stage act", "crawl page"],
                "guardrail": "no credentials, safe sites"},
    "analyst": {"tools": ["xlsx read", "pdf search", "truth check"],
                "guardrail": "numbers need sources"},
}


def agents_registry() -> str:
    lines = [f"🤖 AGENT REGISTRY — {len(AGENT_REGISTRY)} specialists:"]
    for name, spec in sorted(AGENT_REGISTRY.items()):
        lines.append(f"  {name}:")
        lines.append(f"    tools: {', '.join(spec['tools'])}")
        lines.append(f"    guardrail: {spec['guardrail']}")
    return "\n".join(lines)


# ---------------------------------------------------------------
# DISPATCHER
# ---------------------------------------------------------------
def handle_advanced_command(text: str, raw: str = ""):
    """storm/deepdive/tools/agents dispatchers — None if no match."""
    t = str(text or "").strip()
    first = t.split(maxsplit=1)[0].casefold() if t.split() else ""
    if first == "storm":
        return storm(t.split(maxsplit=1)[1] if len(t.split(maxsplit=1)) > 1
                     else "")
    if first == "deepdive":
        rest = t.split(maxsplit=1)[1] if len(t.split(maxsplit=1)) > 1 else ""
        topic, _, rounds = rest.partition(" ")
        return deepdive(topic, rounds)
    if first in ("tools", "composio"):
        rest = t.split(maxsplit=1)[1] if len(t.split(maxsplit=1)) > 1 else ""
        return tools_list(rest)
    if first in ("agents",):
        return agents_registry()
    return None
