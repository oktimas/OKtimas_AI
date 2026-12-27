"""Multi-feature decision helper — CrewAI vs AutoGen vs LangGraph vs mem0.

Real-world teams ask "kaunsa framework?" — ye layer aisi decision ko
data-driven banata hai (archived feature sources, maintenance, pattern fit).
House logic; no dependency.

Commands (via handle_repo_command, `feature ...`):
    feature compare [task]                    — recommendation matrix
    feature score <feature> <task>               — single feature fit score
"""

from __future__ import annotations

# Public facts (as of late 2025):
# - microsoft/autogen: ARCHIVED — feature says not for production
# - crewAIInc/crewAI: active, role-based crews
# - langchain-ai/langgraph: active, state-machine workflows
# - mem0ai/mem0: active, memory layer
FEATURES = {
    "crewai": {
        "status": "active", "pattern": "role-based crews",
        "best_for": {"content": 0.9, "research": 0.85, "pipeline": 0.8,
                     "support": 0.75},
        "weak": {"realtime": 0.3, "complex_state": 0.4},
    },
    "autogen": {
        "status": "ARCHIVED (Microsoft says don't use in prod)",
        "pattern": "group chat, speaker selection",
        "best_for": {"content": 0.6, "research": 0.7, "pipeline": 0.5,
                     "support": 0.5},
        "weak": {"production": 0.1, "maintenance": 0.1},
    },
    "langgraph": {
        "status": "active", "pattern": "state graph, conditional edges",
        "best_for": {"pipeline": 0.95, "complex_state": 0.95,
                     "realtime": 0.8, "research": 0.75},
        "weak": {"content": 0.5, "support": 0.55},
    },
    "mem0": {
        "status": "active", "pattern": "persistent memory",
        "best_for": {"support": 0.9, "research": 0.7, "personalization": 0.9},
        "weak": {"pipeline": 0.2, "realtime": 0.3},
    },
}

TASK_SYNONYMS = {
    "content": {"content", "writing", "copy", "blog", "marketing"},
    "research": {"research", "analysis", "dig", "explore"},
    "pipeline": {"pipeline", "workflow", "etl", "automation", "process"},
    "support": {"support", "chatbot", "help", "assistant", "customer"},
    "complex_state": {"state", "complex", "graph", "multi-step"},
    "realtime": {"realtime", "live", "streaming"},
    "personalization": {"personal", "memory", "remember"},
}


def _normalize_task(task: str) -> str:
    t = str(task or "").strip().casefold()
    for key, words in TASK_SYNONYMS.items():
        if t in words:
            return key
    for key, words in TASK_SYNONYMS.items():
        if any(w in t for w in words):
            return key
    return "content"


def repo_score(feature: str, task: str) -> str:
    r = FEATURES.get(str(feature or "").strip().casefold())
    if r is None:
        return (f"❌ Feature '{feature}' nahi — available: "
                + ", ".join(sorted(FEATURES)))
    key = _normalize_task(task)
    if key in r["best_for"]:
        fit = r["best_for"][key]
    elif key in r["weak"]:
        fit = r["weak"][key]
    else:
        fit = 0.5
    penalty = 0.0
    if "ARCHIVED" in r["status"]:
        penalty = 0.5
    score = max(0.0, round(fit - penalty, 2))
    verdict = ("✅ FIT" if score >= 0.7 else
               "⚠️ USABLE" if score >= 0.4 else "❌ AVOID")
    return (f"📊 {feature.casefold()} for {key}: {score} → {verdict}\n"
            f"   status: {r['status']} | pattern: {r['pattern']}")


def repo_compare(task: str = "") -> str:
    key = _normalize_task(task)
    lines = [f"🧭 COMPARISON for task '{key}':"]
    ranked = sorted(
        ((name, max(0.0, round((r["best_for"].get(key)
                                or r["weak"].get(key, 0.5))
                               - (0.5 if "ARCHIVED" in r["status"] else 0),
                               2)))
         for name, r in FEATURES.items()),
        key=lambda p: p[1], reverse=True)
    for name, sc in ranked:
        verdict = ("✅ FIT" if sc >= 0.7 else
                   "⚠️ USABLE" if sc >= 0.4 else "❌ AVOID")
        lines.append(f"  {verdict} {name}: {sc}")
    best = ranked[0][0]
    lines.append(f"\n💡 RECOMMENDATION: {best} for {key} tasks."
                 + (" (autogen archived — production se door rakho)"
                    if best == "autogen" else ""))
    return "\n".join(lines)


def handle_repo_command(text: str, raw: str = ""):
    """`feature ...` dispatcher — None if not a feature command."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("repo", "feature"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "compare":
        return repo_compare(rest)
    if sub == "score":
        feature, _, task = rest.partition(" ")
        return repo_score(feature, task)
    return "❌ feature commands: compare [task] | score <feature> <task>"
