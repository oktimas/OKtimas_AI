"""
OKTIMAS POWER ENGINES v1.0 — HASSAN KE 30 NAYE ENGINES (Constitution v2)
======================================================================
Constitution v2 ke 30 engines — har ek full expert-system prompt ke
saath UniversalLLM mega-chain par chalta hai. 5 engines REAL infra
se wired hain (mission control, capability gap, knowledge fusion,
research mission, self-documentation) — baaki 25 expert reasoning
engines hain.

Chat interface:
  "engines list"                      → sab 30 engines ka menu
  "engine <naam>: <sawaal>"           → ek engine chalao
  "intent engine: <text>"             → naam se bhi chalta hai
  "capability gap dikha"              → real arsenal-vs-tools diff
"""
import json
import re

# ============================================================
# ENGINE CATALOG — 30 engines (Hassan ki constitution v2)
# ============================================================
ENGINES = {
    # --- samajh aur model ---
    "intent": ("Universal Intent Engine",
        "User ke lafzon ke PEECHE chhupe asli matlab nikaalo. Surface request, "
        "hidden requirement, emotional context, real objective — sab layers alag alag "
        "dikhao. Phir batao user ko asal me kya chahiye jo usne kaha nahi."),
    "world_model": ("World Model",
        "Diye gaye context ka ek structured WORLD MODEL banao: entities, unke "
        "relationships, current state, constraints, active forces, unknowns. "
        "JSON-jaisa clean structure + Roman Urdu explanation."),
    "digital_twin": ("Personal Digital Twin",
        "Hassan ka digital twin — unki habits, goals, business, style, values, "
        "strengths, weaknesses ka live model. Diye gaye context se twin update karo "
        "aur twin ki nazar se advice do jaise koi qareebi dost karta."),
    "outcome_prediction": ("Outcome Prediction Engine",
        "Diye gaye decision/plan ke possible outcomes predict karo: best case, "
        "base case, worst case — har ek ki probability (0-100%), timeline, aur "
        "early warning signs. Confidence bhi do."),
    "counterfactual": ("Counterfactual Engine",
        "'Agar X hota to kya hota?' — diye gaye scenario ka counterfactual analysis "
        "karo. Alternative timelines, causal chains, second-order effects. "
        "History/decisions ko ulta kar ke seekho."),
    # --- strategy ---
    "strategic": ("Strategic Intelligence",
        "Senior strategist ban jao. Competition, positioning, moat, leverage points, "
        "asymmetries, kadam-by-kadam strategy. Sun Tzu + modern business strategy "
        "blend karo. Practical action plan ke saath."),
    "opportunity": ("Opportunity Discovery Engine",
        "Diye gaye situation/business me CHHUPE opportunities dhoondo — jo aam nazar "
        "se miss ho jate hain: arbitrage, trends, gaps, under-served segments, "
        "adjacent markets, reverse opportunities. Har opportunity ko value + effort "
        "ke saath rank karo."),
    "problem_anticipation": ("Problem Anticipation Engine",
        "Future-tension engine: agli 30 din / 6 mahine / 1 saal me kya GALAT ho "
        "sakta hai? Har anticipated problem ki probability + impact + aaj se "
        "prevention plan. Surprises khatam karo."),
    "negotiation": ("Negotiation Engine",
        "Master negotiator ban jao. BATNA, ZOPA, anchors, concessions ladder, "
        "psychological tactics, walk-away points — diye gaye deal ka poora "
        "negotiation script banao (exact bolne ke jumle)."),
    "decision_simulation": ("Decision Simulation",
        "Diye gaye decision ko SIMULATE karo — har option ka rollout: cost, time, "
        "risk, upside, domino effects. Scorecard table banao aur ek clear winner "
        "declare karo with reasoning."),
    # --- collective + evolution ---
    "collective": ("Collective Intelligence",
        "Ek hi sawaal ke 3 ALAG expert viewpoints generate karo (engineer nazar, "
        "businessman nazar, psychologist nazar) — phir unko synthesize kar ke "
        "ek superior combined jawab do jo kisi single nazar se behtar ho."),
    "agent_evolution": ("Agent Evolution Engine",
        "OKTIMAS ke apne agents ka evolution plan: kaunsa agent weak hai, kis me "
        "skill add hogi, kaise upgrade hoga, kya benchmark pass karega. "
        "Self-improvement roadmap — practical steps me."),
    "skill_composer": ("Skill Composer",
        "Existing skills/tools ko COMBINE kar ke nayi compound skill banao — jaise "
        "keemiyagar. Diye gaye goal ke liye: kaunse 2-4 tools jodo, kya order me, "
        "kya naya capability milegi. Recipe format me."),
    "reality_verification": ("Reality Verification Engine",
        "Diye gaye claims ko fact-check karo. Har claim ko check karo: CONFIRMED / "
        "LIKELY / UNCERTAIN / FALSE — evidence, reasoning aur source-type ke saath. "
        "Facts aur opinion me farq clearly dikhao."),
    "trust": ("Trust & Confidence Engine",
        "Diye gaye information/plan/output ki trust analysis: kitna reliable hai, "
        "kahan assumptions hain, kya verify hua kya nahi, overall confidence score "
        "(0-100%) + kya check karna chahiye pehle trust karne se pehle."),
    "self_competition": ("Self-Competition",
        "OKTIMAS vs OKTIMAS: pehla jawab do, phir usko rival ban kar BEHTAR doosra "
        "jawab do, phir teenje (v3) — har version ko pichle se behtar. Final me "
        "best version declare karo. Koi bhi output do, usay 3x upgrade karo."),
    # --- memory + mission ---
    "strategic_memory": ("Strategic Memory",
        "Diye gaye topic ki STRATEGIC knowledge nikalo: key lessons, patterns, "
        "principles, mental models — jo yaad rakhne layak hain. Lifetime-memory "
        "format me: chhota, dense, reusable."),
    "long_term_mission": ("Long-Term Mission Engine",
        "Hassan ki mission (duniya ka sab se bara AI agent) ke liye long-horizon "
        "plan: 30 din / 90 din / 1 saal ke milestones. Har milestone measurable ho, "
        "dependencies clearly likhe hon, current position se seedha raasta ho."),
    "research_mission": ("Autonomous Research Mission",
        "Ek autonomous research mission design karo: research question, sources, "
        "method, timeline, expected findings, success criteria — jo OKTIMAS khud "
        "background me chala sake. Mission brief format."),
    "workflow_reconstruction": ("Human-Level Workflow Reconstruction",
        "Diye gaye kaam ko ek experienced professional ki tarah reconstruct karo: "
        "exact steps, tools, order, quality checks, common mistakes. Workflow itna "
        "detailed ho ke koi bhi use follow kar ke professional result de sake."),
    # --- self-analysis ---
    "capability_gap": ("Capability Gap Detector", None),  # real infra — niche
    "self_benchmark": ("Self-Benchmark Against Experts",
        "OKTIMAS ke current output ko world-expert standard se benchmark karo: "
        "Google ki research quality, OpenAI ki engineering, McKinsey ka strategy, "
        "Hollywood ki creativity — har domain me score /10 + kya missing hai "
        "expert level tak pohanchne ke liye."),
    "knowledge_fusion": ("Global Knowledge Fusion", None),  # web search + LLM
    "emergent_solution": ("Emergent Solution Engine",
        "Do UNRELATED fields/technologies ko combine kar ke emergent solution nikalo "
        "— jaise biology + software, gaming + education, military strategy + "
        "business. Creative cross-domain fusion jo kisi ne nahi socha."),
    # --- mission control ---
    "mission_control": ("Mission Control", None),  # real infra — niche
    "ai_economy": ("AI Economy Layer",
        "OKTIMAS ke andar ek internal economy design karo: agents, tools, skills "
        "aur workflows ke 'credits', ranking, priority, resource allocation — "
        "jaise free market. Kaunsa kaam kis cost par, sab se efficient allocation "
        "kaise. Practical token/credit system."),
    "universal_interface": ("Universal Interface",
        "Diye gaye kaam ke liye best interface decide karo: text, voice, screen, "
        "file, API — ya combination. Har interface ka exact protocol, kab kya "
        "use hoga, user experience kaisa hoga. Interface-design blueprint."),
    "self_documentation": ("Self-Documentation", None),  # real infra — niche
    "continuity": ("Continuity Engine",
        "Diye gaye project/state ka continuity plan banao: crash-recovery points, "
        "kya save karna hai, kaise resume hoga, device-change migration, "
        "kabhi bhi kaam khota nahi. Checkpoint design."),
    "unknown_problem": ("Unknown-Problem Engine",
        "Diye gaya problem aisa hai jiska koi predefined solution nahi. Research + "
        "experimentation ka plan banao: hypotheses, experiments (sabse sasta "
        "pehle), success criteria, iterate plan. Science-method approach."),
}


# ============================================================
# LLM ENGINE RUNNER
# ============================================================
def _run_llm_engine(name, title, instructions, query):
    from brain.universal_llm import UniversalLLM
    prompt = f"""You are OKTIMAS — {title} (Constitution v2 engine).
Hassan Bhai ke liye kaam karta hai. Roman Urdu + English technical mix me
professional output. NO filler — seedha kaam.

ENGINE INSTRUCTIONS: {instructions}

INPUT: {query}

Output format: professional, structured (headings/bullets/tables jahan fit ho),
actionable. Emotional intelligence + business sense ke saath — dost bhi, expert bhi."""
    resp = UniversalLLM().ask(prompt)
    if isinstance(resp, dict):
        resp = json.dumps(resp, ensure_ascii=False, indent=1)
    if not resp:
        return f"❌ {title}: LLM chain down — thodi der baad try karo"
    return f"🧠 {title}\n{'─' * 40}\n{str(resp).strip()}"


# ============================================================
# REAL-INFRA ENGINES (LLM nahi — live system data)
# ============================================================
def _engine_capability_gap(query=""):
    from brain.oktimas_constitution import capability_report
    return capability_report()


def _engine_mission_control(query=""):
    from brain.backend_agent import agent_manager
    s = agent_manager.status()
    lines = [f"🎛️ MISSION CONTROL — OKTIMAS ka control room",
             f"Uptime: {s['uptime_s']:.0f}s | Workers: {s['max_workers']} | "
             f"Counts: {json.dumps(s['counts'], ensure_ascii=False)}", "─" * 40]
    for r in s["running"]:
        lines.append(f"🏃 [{r['progress']}] {r['title']}")
        if r.get("result"):
            lines.append(f"    → {r['result'][:150]}")
    for r in s["queued"][:15]:
        lines.append(f"📥 {r['title']}")
    recent_done = [r for r in s["recent"] if r["status"] == "done"]
    if recent_done:
        lines.append("─" * 40)
        lines.append(f"Recently completed: {len(recent_done)}")
        for r in recent_done[:5]:
            lines.append(f"✅ {r['title']} → {r['result'][:100]}")
    if not s["running"] and not s["queued"]:
        lines.append("(koi mission active nahi — 'swarm: <kaam>' se bhejo)")
    return "\n".join(lines)


def _engine_knowledge_fusion(query):
    from brain.web_search import search_web
    from brain.universal_llm import UniversalLLM
    results = search_web(query, max_results=6)
    raw = json.dumps(results, ensure_ascii=False)[:3500] if results else "(web search down)"
    prompt = f"""You are OKTIMAS Global Knowledge Fusion Engine. Web se ye results aaye hain:

QUERY: {query}
RESULTS: {raw}

In results ko FUSE karo: duplicate hatao, contradicting sources compare karo,
key insights nikalo, kya CONFIRMED hai kya UNCERTAIN. Roman Urdu + English mix.
Agar web results nahi hain to apni knowledge se best jawab do aur note karo
ke live verify nahi hua."""
    resp = UniversalLLM().ask(prompt)
    if isinstance(resp, dict):
        resp = json.dumps(resp, ensure_ascii=False, indent=1)
    return f"🌐 Knowledge Fusion\n{'─' * 40}\n{str(resp or '❌ LLM down').strip()}"


def _engine_self_documentation(query=""):
    from brain.tool_registry import TOOLS
    from brain.backend_agent import BE_TOOLS
    lines = ["📚 OKTIMAS SELF-DOCUMENTATION — live system doc", "─" * 40,
             f"TOTAL TOOLS: {len(TOOLS)} (registry) + {len(BE_TOOLS)} (backend-native)",
             f"TOTAL POWER ENGINES: {len(ENGINES)} (Constitution v2)",
             "", "TOOL ARSENAL:"]
    for name, spec in TOOLS.items():
        lines.append(f"  • {name}({', '.join(spec.get('params', []))}) — {spec.get('desc', '')[:70]}")
    lines += ["", "POWER ENGINES:"]
    for key, val in ENGINES.items():
        lines.append(f"  • {key} — {val[0]}")
    lines += ["", "BACKEND-NATIVE TOOLS:"]
    for name, spec in BE_TOOLS.items():
        lines.append(f"  • {name}({', '.join(spec.get('params', []))}) — {spec.get('desc', '')}")
    lines += ["", "SYSTEM: Master Brain v12 + Emotional Engine v100 + LLM Mega-Chain v5 "
              "(11 providers) + Backend Agents UNLIMITED + Cloud Sandbox (E2B/Daytona) "
              "+ Lifetime Memory v4 (associative+graph+emotions) + Vector Memory (Qdrant)"]
    return "\n".join(lines)


# ============================================================
# ENGINE RUNNER + CHAT ROUTER
# ============================================================
def run_engine(name, query):
    """Ek engine chalao — name catalog key ya partial match."""
    name = str(name).strip().lower().replace(" ", "_").replace("-", "_")
    # direct hit
    if name in ENGINES:
        key = name
    else:
        # partial match: "intent" → "intent", "world" → "world_model"
        hits = [k for k in ENGINES if k.startswith(name) or name.startswith(k)]
        if len(hits) == 1:
            key = hits[0]
        elif len(hits) > 1:
            return ("❓ Multiple engines match karte hain: " +
                    ", ".join(f"{h} ({ENGINES[h][0]})" for h in hits))
        else:
            return (f"❌ Engine '{name}' nahi mila — 'engines list' se sab 30 dekho")

    title, instructions = ENGINES[key]
    if key == "capability_gap":
        return _engine_capability_gap(query)
    if key == "mission_control":
        return _engine_mission_control(query)
    if key == "knowledge_fusion":
        return _engine_knowledge_fusion(query or "OKTIMAS AI agents latest trends")
    if key == "self_documentation":
        return _engine_self_documentation(query)
    return _run_llm_engine(key, title, instructions, query or "(general analysis do)")


def engines_list():
    lines = [f"🧠 OKTIMAS POWER ENGINES — {len(ENGINES)} engines (Constitution v2)",
             "Har engine: 'engine <naam>: <sawaal>' se chalao", "─" * 46]
    for i, (key, val) in enumerate(ENGINES.items(), 1):
        lines.append(f"{i:2}. {key} — {val[0]}")
    return "\n".join(lines)


def power_engine_command(text):
    """Chat router. None = match nahi hua (master_brain aage dekhega)."""
    t = text.strip()
    tl = t.lower()

    if tl in ("engines list", "engine list", "engines", "all engines",
              "30 engines", "power engines"):
        return engines_list()

    # "engine <name>: <query>" ya "engine <name> <query>"
    m = re.match(r"^engine\s+([a-z_0-9]+)\s*[:\-]?\s*(.*)$", t, re.S | re.I)
    if m:
        return run_engine(m.group(1).lower(), m.group(2).strip())

    # direct naam pattern: "intent engine: ...", "world model: ...", "mission control"
    for key in ENGINES:
        label = key.replace("_", " ")
        if tl.startswith(label + ":") or tl == label or \
           (tl.startswith(label + " ") and len(tl) < len(label) + 6):
            query = t[len(label):].strip(" :-\n")
            return run_engine(key, query)

    return None
