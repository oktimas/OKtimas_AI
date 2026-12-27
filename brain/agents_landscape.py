"""Agents Landscape Layer — brain/agents_landscape.py

Feature sources adopted (pattern: curated awesome-lists as knowledge base):
  e2b-dev/awesome-ai-agents, slavakurilyak/awesome-ai-agents,
  jim-schwoebel/awesome_ai_agents, kyrolabs/awesome-agents,
  yzfly/Awesome-AGI-Agents, e2b-dev/awesome-sdks-for-ai-agents

Purpose: OKTIMAS ke liye "duniya mein kya hai" ka map — kaunsa framework,
kaunsi capability, humare paas kya hai / kya nahi. Competition radar.

Commands (via handle_landscape_command, `landscape ...`):
    landscape frameworks [cat]   — framework categories
    landscape sdks               — SDK catalog
    landscape gap                — OKTIMAS vs duniya (missing features)
    landscape top                — top-rated agents
"""

from __future__ import annotations

# Curated landscape (from the awesome-lists' consensus entries)
FRAMEWORKS = {
    "orchestration": [

        ("LangChain", "chains + tools + agents", "✅ brain/langchain_layer"),
        ("LangGraph", "graph state machines", "✅ brain/langgraph_workflow"),
        ("CrewAI", "role-based crews", "✅ brain/crew_layer"),
        ("AutoGen/AG2", "group chat", "✅ brain/groupchat_layer"),
        ("Semantic Kernel", "skills + planning", "✅ brain/sk_layer"),
        ("Pydantic AI", "typed agents + tools", "✅ brain/pai_layer"),
        ("Microsoft Agent Framework", "agents + tools", "✅ brain/agent_framework_layer"),
        ("smolagents", "code-agent + tools", "✅ brain/smolagents_layer"),
        ("LlamaIndex", "retrieval + indexes", "✅ brain/llama_index_layer"),
        ("Haystack", "pipelines + docs", "✅ brain/haystack_layer"),
        ("MCP Python SDK", "model context protocol", "✅ brain/mcp_layer"),
        ("Mastra", "AI agent evaluation", "✅ brain/mastra_layer"),
        ("Agno", "agent framework", "✅ brain/agno_layer"),
        ("MetaGPT", "SOP software company", "✅ brain/metagpt_layer"),
        ("OpenAI Agents", "handoffs+guardrails", "✅ brain/oai_agents"),
        ("Google ADK", "multi-agent hierarchy", "✅ brain/adk_layer"),
        ("MAF", "middleware pipeline", "✅ brain/maf_layer"),
    ],
    "voice": [
        ("LiveKit Agents", "voice runtime", "✅ brain/voice_layer"),
        ("Pipecat", "voice pipeline", "✅ brain/voice_layer"),
        ("Vapi/Retell", "managed voice API", "⏭ hosted service"),
    ],
    "coding": [
        ("Aider", "feature-map edits", "✅ brain/aider_layer"),
        ("OpenHands", "event loop", "✅ brain/hands_layer"),
        ("SWE-agent", "benchmark agent", "✅ brain/agent_100 swe"),
        ("Devin-class", "closed source", "⏭ N/A"),
    ],
    "memory": [
        ("mem0", "vector memory", "✅ brain/memory_layer"),
        ("Letta/MemGPT", "block memory", "✅ brain/letta_memory"),
        ("Zep", "temporal knowledge graph", "✅ brain/agent_100 zep"),
    ],
    "browser": [
        ("browser-use", "LLM-friendly control", "✅ browser element_map"),
        ("Stagehand", "act/extract/observe", "✅ brain/stagehand_layer"),
        ("Skyvern", "vision-based", "✅ brain/agent_100 skyvern"),
    ],
    "computer-use": [
        ("Anthropic Computer Use", "screenshot loop", "✅ brain/cu_v3"),
        ("OpenAI CUA", "computer-using agent", "⏭ via facade"),
        ("UI-TARS", "GUI agent model", "✅ vision_layer"),
    ],
}

SDKS = {
    "llm": ["anthropic", "openai", "google-genai", "groq", "mistral",
            "cohere", "litellm (universal)"],
    "voice": ["livekit", "deepgram", "elevenlabs", "cartesia", "assemblyai"],
    "tools": ["composio", "mcp", "langchain-tools"],
    "vector": ["chroma", "pinecone", "qdrant", "weaviate", "pgvector"],
    "eval": ["promptfoo", "langfuse", "braintrust", "deepeval"],
}

MISSING_ANALYSIS = [
    ("Voice hosting (LiveKit cloud/Vapi)", "P3 — self-host baad mein"),
    ("Managed integrations (Composio cloud)", "P3 — local composio pattern done"),
    ("World #1 proof vs Claude/GPT/Devin", "P1 — Real Benchmarks live vs-runs"),
    ("Own SOTA foundation model", "P1 — providers pe depend"),
]


def frameworks(category: str = "") -> str:
    cat = category.casefold()
    if cat and cat not in FRAMEWORKS:
        return ("❌ Categories: " + ", ".join(sorted(FRAMEWORKS)))
    cats = [cat] if cat else sorted(FRAMEWORKS)
    lines = ["🌍 AGENT FRAMEWORK LANDSCAPE:"]
    for c in cats:
        lines.append(f"\n  ▸ {c.upper()}:")
        for name, what, status in FRAMEWORKS[c]:
            lines.append(f"    {status:35} {name} — {what}")
    return "\n".join(lines)


def sdks_list() -> str:
    lines = ["🧰 SDK CATALOG (awesome-sdks-for-ai-agents consensus):"]
    for cat, items in SDKS.items():
        lines.append(f"  {cat}: {', '.join(items)}")
    return "\n".join(lines)


def gap_analysis() -> str:
    lines = ["🔍 OKTIMAS vs WORLD — GAP ANALYSIS:"]
    have = sum(1 for cat in FRAMEWORKS.values()
               for _, _, s in cat if s.startswith("✅"))
    total = sum(len(v) for v in FRAMEWORKS.values())
    lines.append(f"  Coverage: {have}/{total} framework categories live")
    lines.append("\n  Missing (prioritized):")
    for item, note in MISSING_ANALYSIS:
        lines.append(f"    • {item} — {note}")
    lines.append("\n  Strengths (kisi ke paas nahi):")
    lines.append("    • Urdu NLP layer (detect/translit) — Pakistani market edge")
    lines.append("    • Empire Kernel (cross-agent shared brain)")
    lines.append("    • Trust Engine (agentguard port) + Real Benchmarks")
    lines.append("    • Trust & Control Core (approval tiers, audit)")
    return "\n".join(lines)


def top_agents() -> str:
    return (
        "🏆 TOP AGENTS (awesome-lists consensus, late 2025):\n"
        "  Coding:    Claude Code, Aider, Cursor, OpenHands, SWE-agent\n"
        "  General:   Manus, AutoGPT lineage, BabyAGI lineage\n"
        "  Browser:   browser-use, Stagehand, Skyvern, Operator\n"
        "  Voice:     LiveKit agents, Pipecat, Vapi, Retell\n"
        "  Research:  gpt-researcher, STORM, open_deep_research\n"
        "  OKTIMAS in sab ke patterns ke saath — unique: Urdu + Trust + Kernel")


# ---------------------------------------------------------------
# DISPATCHER
# ---------------------------------------------------------------
def handle_landscape_command(text: str, raw: str = ""):
    """`landscape ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=1)
    if not parts or parts[0] != "landscape":
        return None
    rest = parts[1] if len(parts) > 1 else ""
    sub, _, body = rest.partition(" ")
    sub = sub.casefold()
    if sub == "frameworks":
        return frameworks(body.strip())
    if sub == "sdks":
        return sdks_list()
    if sub == "gap":
        return gap_analysis()
    if sub == "top":
        return top_agents()
    return ("❌ landscape commands: frameworks [cat] | sdks | gap | top")
