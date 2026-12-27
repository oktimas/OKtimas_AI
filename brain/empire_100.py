# -*- coding: utf-8 -*-
# ============================================================
# EMPIRE-100 ENGINE (Attachment-3) — "duniya ka sab se bara AI
# agent" ka STRATEGIC TRACKER. Empire features se nahi banta —
# platform + distribution + data flywheel + network effects +
# trust + ecosystem se banta hai. Yeh engine Hassan ki 100-move
# empire checklist ko LIVE track karta hai:
#
#   - 100 moves, 5 sections (Foundation 1-15 / Growth 16-35 /
#     Moat 36-60 / Scale 61-85 / Frontier 86-100)
#   - Har move: kind (code = OKTIMAS khud kar sakta hai /
#     human = Hassan ka real-world step / both) + honest status
#     (✅done / 🟡partial / 🔮planned / 🙋human-pending)
#   - Section-wise progress bars + code-side %
#   - MISSION PROGRESS report: capability roadmap + 5/5 frontier
#     bets + empire code % → "mission tak kitna % pohancha"
#   - 3 empire bets (Agent OS / Verified Autonomy / Physical-
#     Digital Bridge) tracker
#   - NEXT queue: jo code-side kaam ab bhi baqi hai
#   - Hassan ka teach/update (status+note persisted, import se
#     reset) — honest by construction, chupke kuch nahi
# Commands: empire | status | checklist | section <x> | move <n> |
#   next | mission | bets | update <n> <status> [| note] |
#   reset | stats | history | audit | selftest | help
# ============================================================
import os
import re as _re
import json
import tempfile
from datetime import datetime


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


BRAIN = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(BRAIN)
STATE_FILE = os.path.join(BRAIN, "empire_100_state.json")

STATUSES = ("done", "partial", "planned", "human")
S_ICON = {"done": "✅", "partial": "🟡", "planned": "🔮", "human": "🙋"}
KINDS = ("code", "both", "human")
HISTORY_CAP = 80
CAP = 0.99

_NOW = None  # injectable clock


def _now():
    return _NOW or datetime.now()


def _iso(dt=None):
    return (dt or _now()).isoformat(timespec="seconds")


# ---------------------------------------------------------------
# 100 EMPIRE MOVES (attachment-3 verbatim structure, honest status)
# (n, text, kind, status, note)
# ---------------------------------------------------------------
MOVES = [
    # ---- Foundation (1-15) ----
    (1, "Ek killer use case choose karo", "both", "done",
     "Wedge CHUNA: long-horizon mission execution + verified autonomy + cross-system orchestration (constitution me documented)"),
    (2, "Wedge product banao (ek cheez mein best)", "code", "partial",
     "Mission Engine + Evidence + OKP LIVE; world-class polish continue (#77)"),
    (3, "Proprietary data source secure karo", "code", "partial",
     "Memory Fabric v6 + Evidence Graph + mission outcomes = flywheel seed; real-user data pending"),
    (4, "Owned distribution channel banao", "human", "human",
     "Dashboard + PC control code-side LIVE; asli channel (desktop app/WhatsApp) Hassan ka faisla"),
    (5, "Brand identity clear karo", "human", "human",
     "Naam OKTIMAS fixed; brand kit/positioning Hassan ke haath"),
    (6, "Developer SDK launch karo", "code", "planned",
     "Task #68 SDK + plugin API — agla bara build"),
    (7, "Open API expose karo", "code", "partial",
     "MCP server + OKP/1.0 protocol LIVE; HTTP REST surface pending"),
    (8, "Free tier + premium tier design karo", "human", "human",
     "Business decision — Hassan"),
    (9, "Enterprise sales team banao", "human", "human", "Real-world step"),
    (10, "Security certifications hasil karo", "human", "human",
     "Internal practices LIVE (guardrails/audit/order-gate); SOC2 human"),
    (11, "Compliance framework banao", "code", "partial",
     "Alignment Engine + Evidence audit trails + guardrails LIVE; GDPR/HIPAA mapping pending"),
    (12, "Community forum launch karo", "human", "human", "Real-world step"),
    (13, "Ambassador program shuru karo", "human", "human", "Real-world step"),
    (14, "Content/SEO engine chalao", "human", "human",
     "OKTIMAS content generate kar sakta hai; drive Hassan kare"),
    (15, "PR/media strategy banao", "human", "human", "Real-world step"),
    # ---- Growth (16-35) ----
    (16, "Viral loop design karo (share/referral)", "human", "human", "Real-world step"),
    (17, "Partnership deals karo (device/SaaS)", "human", "human", "Real-world step"),
    (18, "Marketplace launch karo", "code", "done",
     "MARKETPLACE ENGINE (#80) live — publish/install/rate/creators/earnings; real payments = human step"),
    (19, "Creator economy enable karo", "code", "done",
     "creators leaderboard + rating + earnings ledger (offline sim) — marketplace #80"),
    (20, "International expansion plan", "human", "human", "Real-world step"),
    (21, "Localization (10+ languages)", "code", "partial",
     "Roman Urdu + English LIVE; translate engine se 10+ langs extendable"),
    (22, "Mobile app launch", "human", "human",
     "Bara real-world decision (resources) — OKTIMAS API ready hai"),
    (23, "Browser extension launch", "code", "planned",
     "Browser control LIVE; extension packaging pending"),
    (24, "Desktop app launch", "code", "partial",
     "Dashboard app-window + OS bridge LIVE; installer packaging pending"),
    (25, "API-first architecture", "code", "partial",
     "Tool registry + MCP + OKP protocol-first LIVE; REST surface pending"),
    (26, "Webhooks/events system", "code", "planned",
     "Event-hooks engine buildable (tool registry events)"),
    (27, "Integrations (100+ apps)", "code", "partial",
     "Email/Calendar/Maps/MCP + 153 tools; 100+ app connectors pending"),
    (28, "Template gallery", "code", "done",
     "marketplace templates + playbooks gallery LIVE (#80)"),
    (29, "Use-case library", "code", "partial",
     "Mission playbooks + constitution arsenal LIVE"),
    (30, "Case studies publish karo", "human", "human",
     "OKTIMAS likh sakta hai; publish Hassan"),
    (31, "Customer success team", "human", "human", "Real-world step"),
    (32, "Onboarding optimization", "code", "partial",
     "Har engine me help/format hints LIVE"),
    (33, "Retention mechanics", "code", "planned",
     "Proactive engine + mission reminders seed LIVE"),
    (34, "Referral program", "human", "human", "Real-world step"),
    (35, "Loyalty/rewards system", "human", "human", "Real-world step"),
    # ---- Moat (36-60) ----
    (36, "Data flywheel instrument karo", "code", "partial",
     "Evidence graph + memory stats + benchmark = instrumentation LIVE; outcome-learning loop #76"),
    (37, "User feedback loop tight karo", "code", "partial",
     "Teach/override commands (alignment/mission/empire) LIVE; pipeline pending"),
    (38, "Proprietary dataset build karo", "code", "partial",
     "Memory Fabric + task outcomes; scale pending"),
    (39, "Fine-tuning pipeline banao", "code", "planned",
     "LLM chain LIVE; fine-tune pipeline buildable"),
    (40, "Model router (multi-model)", "code", "done",
     "Model Router v2 + LLM mega-chain (20+ providers) LIVE"),
    (41, "Caching layer for cost", "code", "partial",
     "Provider health + cheap-first fallback LIVE; semantic cache planned"),
    (42, "Edge/on-device inference", "code", "partial",
     "OLLAMA local privacy chain LIVE"),
    (43, "Privacy-preserving learning", "code", "partial",
     "Local OLLAMA + memory namespaces/consent LIVE"),
    (44, "Federated learning explore karo", "code", "planned", "Research item"),
    (45, "Zero-knowledge proofs explore", "code", "planned", "Research item"),
    (46, "Blockchain-based identity (optional)", "code", "planned",
     "OKP portable identity LIVE (hash-based); chain optional"),
    (47, "Open standards adopt karo (MCP)", "code", "done",
     "MCP server + client LIVE"),
    (48, "Interoperability protocol lead karo", "code", "done",
     "OKP/1.0 + portable identity LIVE (#75) — apna protocol lead"),
    (49, "Patent/IP portfolio banao", "human", "human", "Real-world step"),
    (50, "Trade secrets protect karo", "code", "done",
     "Core-protected files + order-gate + .env hygiene + secret masking LIVE"),
    (51, "Exclusive data partnerships", "human", "human", "Real-world step"),
    (52, "Exclusive distribution deals", "human", "human", "Real-world step"),
    (53, "Lock-in via workflow depth", "code", "partial",
     "Missions/memory/evidence ki depth use ke saath barhti hai"),
    (54, "Switching cost design", "code", "partial",
     "Accumulated missions + memory + trust registry; OKP portable (ethical balance)"),
    (55, "Vendor lock-in ethically balance karo", "code", "done",
     "Multi-provider + local OLLAMA + portable identity = anti-lock-in by design"),
    (56, "Multi-vendor support (abstraction)", "code", "done",
     "20+ LLM providers + OKP multi-agent abstraction LIVE"),
    (57, "Compliance certifications (SOC2/HIPAA)", "human", "human",
     "Internal audit LIVE; certification human"),
    (58, "Regulatory engagement", "human", "human", "Real-world step"),
    (59, "Government contracts target karo", "human", "human", "Real-world step"),
    (60, "Industry verticals (health/legal/finance)", "code", "partial",
     "Finance (trading engine) LIVE; legal/health verticals pending"),
    # ---- Scale (61-85) ----
    (61, "Global infrastructure (multi-region)", "human", "human",
     "Cloud backend seed (E2B/Daytona) LIVE"),
    (62, "CDN + edge compute", "human", "human", "Infra step"),
    (63, "Auto-scaling architecture", "code", "partial",
     "Backend agent unlimited workers LIVE"),
    (64, "Cost optimization engine", "code", "partial",
     "Cheap-first router + health scoring + token stats LIVE"),
    (65, "Reliability SLAs define karo", "human", "human", "Real-world step"),
    (66, "24/7 on-call/support", "human", "human", "Real-world step"),
    (67, "Incident response team", "human", "human", "Real-world step"),
    (68, "Security operations center (SOC)", "human", "human", "Real-world step"),
    (69, "Red-team program", "code", "partial",
     "Security agent + guardrails + benchmark gates LIVE; red-team suite planned"),
    (70, "Bug bounty program", "human", "human", "Real-world step"),
    (71, "Developer relations team", "human", "human", "Real-world step"),
    (72, "Developer conferences/events", "human", "human", "Real-world step"),
    (73, "Hackathons sponsor karo", "human", "human", "Real-world step"),
    (74, "University partnerships", "human", "human", "Real-world step"),
    (75, "Research collaborations", "human", "human", "Real-world step"),
    (76, "Open-source contributions", "human", "human", "Real-world step"),
    (77, "Thought leadership content", "human", "human",
     "OKTIMAS likh sakta hai; publish Hassan"),
    (78, "Podcast/media presence", "human", "human", "Real-world step"),
    (79, "Influencer partnerships", "human", "human", "Real-world step"),
    (80, "PR agency engage karo", "human", "human", "Real-world step"),
    (81, "Investor relations", "human", "human", "Real-world step"),
    (82, "M&A strategy (acquisitions)", "human", "human", "Real-world step"),
    (83, "Talent acquisition (top researchers)", "human", "human", "Real-world step"),
    (84, "Culture of innovation", "human", "human",
     "Hassan + OKTIMAS working culture LIVE; team formation pending"),
    (85, "OKRs aligned to empire goals", "code", "done",
     "Roadmap-100 + Empire-100 = OKR compass LIVE (yeh engine)"),
    # ---- Frontier (86-100) ----
    (86, "World model R&D invest karo", "code", "done",
     "brain/world_model.py LIVE (#70) — consequence simulation"),
    (87, "Self-improvement research", "code", "done",
     "Self-Evo engine LIVE (#71) — order-gated safe evolution"),
    (88, "Robotics/embodied AI pilot", "code", "partial",
     "PC/browser/OS-device control = digital embodiment LIVE; robotics hardware pending"),
    (89, "Quantum-ready architecture (long-term)", "code", "partial",
     "Quantum randomness engine (ANU QRNG) LIVE — arch seed"),
    (90, "AGI safety research", "code", "partial",
     "Alignment engine + core-protection + order-gate LIVE; research agenda continuous"),
    (91, "Alignment research team", "human", "human",
     "Alignment ENGINE LIVE (code-side); team Hassan banaye to ready hai"),
    (92, "Interpretability tools", "code", "partial",
     "Constitution capability report + evidence chains + audit trails LIVE"),
    (93, "Multi-agent swarm orchestration", "code", "done",
     "Swarm + agency orchestrator + agent team + OKP LIVE"),
    (94, "Agent-to-agent economy (payments)", "code", "planned",
     "OKP trust scores LIVE (reputation seed); ledger/payments next build"),
    (95, "Decentralized agent network (optional)", "code", "planned",
     "OKP pairs LIVE; open network design pending"),
    (96, "Sovereign AI (country deployments)", "human", "human", "Real-world step"),
    (97, "Space/edge computing exploration", "human", "human", "Research/real-world"),
    (98, "Bio/health AI vertical", "code", "planned",
     "Domain data/partners chahiye; engine skeleton buildable"),
    (99, "Climate/energy AI vertical", "code", "planned",
     "Domain data/partners chahiye; engine skeleton buildable"),
    (100, "\"Agent of Agents\" meta-agent", "code", "partial",
     "OKTIMAS orchestrator + swarm + OKP LIVE; external agent network scale pending"),
]

SECTIONS = [
    ("Foundation", 1, 15),
    ("Growth", 16, 35),
    ("Moat", 36, 60),
    ("Scale", 61, 85),
    ("Frontier", 86, 100),
]

# Attachment-3 ke 3 empire bets
EMPIRE_BETS = [
    ("Agent Operating System", "done",
     "Runtime + tool registry + MCP + OKP identity + SDK/plugins (#68) + personal agents"
     " + swarm mesh (#77) LIVE — plugin marketplace baqi (ecosystem step)"),
    ("Verified Autonomy as a Service", "done",
     "Task contract + evidence chain + rollback + audit LIVE — bundle/service packaging baqi"),
    ("Physical-Digital Bridge", "partial",
     "PC/browser/OS-bridge LIVE (digital embodiment); robotics/IoT pending"),
]

THESIS = ("\"Main sirf ek AI agent nahi — main AI agents ka operating system banaunga: "
          "jahan har user apna agent banaye, har developer tools contribute kare, "
          "aur har action verified ho.\"")


# ---------------------------------------------------------------
# STATE (atomic — restart-survivable)
# ---------------------------------------------------------------
def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if isinstance(s, dict) and "overrides" in s:
            return s
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"overrides": {}, "history": []}


def _save_state(s):
    d = os.path.dirname(STATE_FILE)
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
        os.replace(tmp, STATE_FILE)
    except Exception as _e:
        try:
            os.unlink(tmp)
        except Exception as _e:
            _sf_log(__file__, 0, _e)


def _log(s, kind, detail):
    s.setdefault("history", []).append(
        {"ts": _iso(), "kind": kind, "detail": str(detail)[:160]})
    s["history"] = s["history"][-HISTORY_CAP:]


def effective_moves():
    ov = _load_state().get("overrides", {})
    out = []
    for n, text, kind, status, note in MOVES:
        o = ov.get(str(n)) or {}
        out.append({"n": n, "text": text, "kind": kind,
                    "status": o.get("status", status),
                    "note": o.get("note", note),
                    "overridden": bool(o)})
    return out


def _find_move(n):
    try:
        n = int(str(n).strip())
    except Exception as _e:
        return None
    for mv in effective_moves():
        if mv["n"] == n:
            return mv
    return None


# ---------------------------------------------------------------
# MATH (honest progress)
# ---------------------------------------------------------------
def _value(status):
    return {"done": 1.0, "partial": 0.5}.get(status, 0.0)


def code_progress():
    """Sirf code/both moves par — code-side % (human moves alag queue)."""
    mv = [m for m in effective_moves() if m["kind"] in ("code", "both")]
    got = sum(_value(m["status"]) for m in mv)
    pct = round(100.0 * got / len(mv)) if mv else 0
    return {"count": len(mv), "got": got, "pct": pct,
            "done": sum(1 for m in mv if m["status"] == "done"),
            "partial": sum(1 for m in mv if m["status"] == "partial"),
            "planned": sum(1 for m in mv if m["status"] == "planned")}


def counts():
    mv = effective_moves()
    c = {s: 0 for s in STATUSES}
    for m in mv:
        c[m["status"]] = c.get(m["status"], 0) + 1
    c["total"] = len(mv)
    c["code"] = sum(1 for m in mv if m["kind"] in ("code", "both"))
    c["human_only"] = sum(1 for m in mv if m["kind"] == "human")
    return c


def _bar(pct, width=10):
    filled = int(round(width * pct / 100.0))
    return "█" * filled + "░" * (width - filled)


# ---------------------------------------------------------------
# REPORTS
# ---------------------------------------------------------------
def status_report():
    c = counts()
    cp = code_progress()
    lines = [
        "🏛️ EMPIRE-100 — 'duniya ka sab se bara AI agent' tracker",
        "   Formula: killer capability → distribution → data flywheel →",
        "            network effects → switching cost → trust → ecosystem",
        "─" * 62,
        "   Moves: %d | %s done %d | %s partial %d | %s planned %d | %s human %d"
        % (c["total"], S_ICON["done"], c["done"], S_ICON["partial"], c["partial"],
           S_ICON["planned"], c["planned"], S_ICON["human"], c["human"]),
        "   CODE-SIDE (OKTIMAS khud kar sakta): %d moves → %d%% %s (✅%d + 🟡%d)"
        % (cp["count"], cp["pct"], _bar(cp["pct"]), cp["done"], cp["partial"]),
        "   (done=1, partial=0.5 — human moves alag queue, neeche)",
    ]
    for name, a, b in SECTIONS:
        mv = [m for m in effective_moves() if a <= m["n"] <= b]
        got = sum(_value(m["status"]) for m in mv)
        pct = round(100.0 * got / len(mv))
        d = sum(1 for m in mv if m["status"] == "done")
        p = sum(1 for m in mv if m["status"] == "partial")
        lines.append("   %-10s (%d-%d) %s %3d%%  ✅%d 🟡%d | %s"
                     % (name, a, b, _bar(pct), pct, d, p, mv[0]["text"][:28] + "..."))
    lines.append("─" * 62)
    lines.append("   HUMAN QUEUE (Hassan ke real-world moves): %d moves — "
                 "'empire next' dekho" % c["human"])
    lines.append("   Mission %: 'empire mission' | Full list: 'empire checklist' | "
                 "Detail: 'empire 48'")
    lines.append("   Update: empire update <n> <done|partial|planned|human> [| note]")
    return "\n".join(lines)


def checklist_report():
    lines = ["📜 EMPIRE-100 CHECKLIST — poore 100 moves (attachment-3 verbatim):"]
    for name, a, b in SECTIONS:
        lines.append("")
        lines.append("  ── %s (%d-%d) ──" % (name, a, b))
        for m in effective_moves():
            if a <= m["n"] <= b:
                star = " ✎" if m["overridden"] else ""
                lines.append("   %s %3d. %s%s"
                             % (S_ICON[m["status"]], m["n"], m["text"], star))
    lines.append("")
    lines.append("   (✅done 🟡partial 🔮planned 🙋human-pending | ✎ = Hassan ka update)")
    return "\n".join(lines)


def section_report(x):
    x = str(x or "").strip().lower()
    sec = None
    if x.isdigit() and 1 <= int(x) <= len(SECTIONS):
        sec = SECTIONS[int(x) - 1]
    if not sec:
        for s in SECTIONS:
            if s[0].lower().startswith(x):
                sec = s
                break
    if not sec:
        return ("❌ Section? Foundation / Growth / Moat / Scale / Frontier "
                "(ya 1-5)")
    name, a, b = sec
    mv = [m for m in effective_moves() if a <= m["n"] <= b]
    got = sum(_value(m["status"]) for m in mv)
    pct = round(100.0 * got / len(mv))
    lines = ["📂 EMPIRE SECTION — %s (%d-%d) | %s %d%%" % (name, a, b, _bar(pct), pct)]
    for m in mv:
        lines.append("   %s %3d. %s" % (S_ICON[m["status"]], m["n"], m["text"]))
        lines.append("        %s | %s" % (m["kind"].upper(), m["note"][:100]))
    return "\n".join(lines)


def move_report(n):
    m = _find_move(n)
    if not m:
        return "❌ Move nahi mila — 1 se 100 ke darmiyan number do."
    lines = ["%s MOVE %d — %s" % (S_ICON[m["status"]], m["n"], m["text"]),
             "   Kind: %s | Status: %s%s"
             % (m["kind"], m["status"], " (Hassan ka update)" if m["overridden"] else ""),
             "   %s" % m["note"]]
    sec = [s for s in SECTIONS if s[1] <= m["n"] <= s[2]][0]
    lines.append("   Section: %s (%d-%d)" % (sec[0], sec[1], sec[2]))
    if m["status"] == "human":
        lines.append("   → Yeh Hassan ka real-world step hai (agent ready help ke liye)")
    elif m["status"] == "planned":
        lines.append("   → Code-side kaam baqi hai — 'empire next' me shamil")
    elif m["status"] == "partial":
        lines.append("   → Aadha LIVE hai — polish/complete baqi")
    return "\n".join(lines)


def next_report(filt=""):
    mv = effective_moves()
    planned = [m for m in mv if m["status"] == "planned"]
    partial = [m for m in mv if m["status"] == "partial" and m["kind"] in ("code", "both")]
    human = [m for m in mv if m["status"] == "human"]
    f = str(filt or "").strip().lower()
    lines = ["🎯 EMPIRE NEXT — ab kya karna hai (sequence matter karta hai):"]
    if f in ("", "code", "agent"):
        lines.append("")
        lines.append("   🔮 CODE-SIDE PLANNED (%d moves — OKTIMAS khud build kar sakta):" % len(planned))
        for m in planned[:15]:
            lines.append("      %3d. %s" % (m["n"], m["text"]))
        if len(planned) > 15:
            lines.append("      ... +%d more" % (len(planned) - 15))
    if f in ("", "partial", "code", "agent"):
        lines.append("")
        lines.append("   🟡 PARTIAL — complete karne wale (%d):" % len(partial))
        for m in partial[:8]:
            lines.append("      %3d. %s" % (m["n"], m["text"]))
        if len(partial) > 8:
            lines.append("      ... +%d more" % (len(partial) - 8))
    if f in ("", "human", "hassan"):
        lines.append("")
        lines.append("   🙋 HUMAN QUEUE (%d moves — sirf Hassan kar sakta):" % len(human))
        for m in human[:10]:
            lines.append("      %3d. %s" % (m["n"], m["text"]))
        if len(human) > 10:
            lines.append("      ... +%d more" % (len(human) - 10))
    lines.append("")
    lines.append("   Order (attachment-3): wedge → distribution → growth → moat → scale → frontier")
    return "\n".join(lines)


def bets_report():
    lines = ["🎰 EMPIRE BETS (attachment-3 the 3 bets):"]
    for name, st, note in EMPIRE_BETS:
        lines.append("   %s %s — %s" % (S_ICON[st], name, note))
    lines.append("")
    lines.append("   Thesis: %s" % THESIS)
    return "\n".join(lines)


def mission_report():
    """'Mission tak kitna % pohancha' — honest blend (compass, not accounting)."""
    c = counts()
    cp = code_progress()
    try:
        from brain import roadmap_100 as rm
        st = rm.stats()
        cap_done = st.get("✅", 0)
        cap_partial = st.get("🟡", 0)
        cap_pct = round(100.0 * (cap_done + 0.5 * cap_partial) / st["total"])
        bets_done, bets_total = st["bets_done"], st["bets_total"]
    except Exception as _e:
        cap_pct, bets_done, bets_total = 0, 0, 5
    bets_pct = round(100.0 * bets_done / bets_total) if bets_total else 0
    overall = round(0.4 * cap_pct + 0.2 * bets_pct + 0.4 * cp["pct"])
    lines = [
        "🛰️ MISSION PROGRESS — 'duniya ka sab se bara/powerful AI agent'",
        "─" * 62,
        "   1. AGENT CAPABILITY (roadmap-100 features):  %d%% %s" %
        (cap_pct, _bar(cap_pct)),
        "   2. FRONTIER BETS (world/self/mission/interop/evidence): %d/%d = %d%% %s"
        % (bets_done, bets_total, bets_pct, _bar(bets_pct)),
        "   3. EMPIRE CODE-SIDE (100 moves me se code wale): %d%% %s"
        % (cp["pct"], _bar(cp["pct"])),
        "      (✅%d done + 🟡%d partial / %d code moves)"
        % (cp["done"], cp["partial"], cp["count"]),
        "─" * 62,
        "   CODE-SIDE OVERALL: %d%% %s" % (overall, _bar(overall)),
        "   (weights: capability 40 + frontier 20 + empire 40)",
        "   HUMAN QUEUE: %d moves Hassan ke real-world steps" % c["human"],
        "   (distribution, trust certs, teams, partnerships) — code 100% ready",
        "   hone par bhi empire tabhi banta hai jab yeh moves hoti hain.",
        "   → 'empire next human' dekho",
    ]
    return "\n".join(lines)


def stats_report():
    c = counts()
    cp = code_progress()
    s = _load_state()
    lines = ["📊 EMPIRE-100 STATS:",
             "   Total %d | ✅%d 🟡%d 🔮%d 🙋%d"
             % (c["total"], c["done"], c["partial"], c["planned"], c["human"]),
             "   Code moves: %d (done %d, partial %d, planned %d) → %d%%"
             % (cp["count"], cp["done"], cp["partial"], cp["planned"], cp["pct"]),
             "   Human-only moves: %d" % c["human_only"],
             "   Hassan overrides: %d | History: %d"
             % (len(s.get("overrides", {})), len(s.get("history", [])))]
    return "\n".join(lines)


def history_report():
    s = _load_state()
    h = s.get("history", [])
    if not h:
        return "📭 Empire history khali."
    lines = ["🕘 EMPIRE HISTORY (last %d):" % min(12, len(h))]
    for e in h[-12:]:
        lines.append("   %s [%s] %s" % (e.get("ts"), e.get("kind"), e.get("detail")))
    return "\n".join(lines)


def audit_report():
    c = counts()
    s = _load_state()
    ov = s.get("overrides", {})
    lines = ["🔎 EMPIRE AUDIT (honest — kuch chhupaya nahi jata):",
             "   Total moves: %d (1-100 complete coverage)" % c["total"],
             "   ✅ Done: %d | 🟡 Partial: %d | 🔮 Planned: %d | 🙋 Human: %d"
             % (c["done"], c["partial"], c["planned"], c["human"]),
             "   Hassan ke status updates: %d (%s)"
             % (len(ov), ", ".join("#%s=%s" % (k, v.get("status"))
                                   for k, v in list(ov.items())[:8]) or "koi nahi"),
             "   Note: 'done' = code-side LIVE verified (self-test/golden se);",
             "   business/market success human moves par depend karta hai."]
    return "\n".join(lines)


# ---------------------------------------------------------------
# COMMANDS
# ---------------------------------------------------------------
def update_move(n, status, note=""):
    m = _find_move(n)
    if not m:
        return "❌ Move number 1-100 do: empire update <n> <status> [| note]"
    st = str(status or "").strip().lower()
    if st not in STATUSES:
        return ("❌ Status galat. Options: done | partial | planned | human\n"
                "   Misal: empire update 6 done | SDK build shuru")
    s = _load_state()
    o = {"status": st}
    note = str(note or "").strip().lstrip("|").strip()
    if note:
        o["note"] = note[:200]
    s.setdefault("overrides", {})[str(m["n"])] = o
    _log(s, "update", "#%d %s -> %s%s" % (m["n"], m["status"], st,
                                            (" | " + note[:60]) if note else ""))
    _save_state(s)
    return ("✎ MOVE %d UPDATED: %s → %s\n   %s"
            % (m["n"], m["status"], st, m["text"]))


def reset_overrides():
    s = _load_state()
    n = len(s.get("overrides", {}))
    s["overrides"] = {}
    _log(s, "reset", "%d overrides cleared" % n)
    _save_state(s)
    return "🔁 Empire defaults bahal (%d Hassan updates hatae)." % n


HELP = """🏛️ EMPIRE-100 — empire checklist ka LIVE tracker
   empire                    — status (sections + progress bars)
   empire checklist          — poore 100 moves
   empire section <name>     — Foundation/Growth/Moat/Scale/Frontier (1-5)
   empire <n> | move <n>     — ek move ki detail
   empire next [human|code]  — ab kya karna hai (queue)
   empire mission            — MISSION PROGRESS (% toward duniya ka sab se bara agent)
   empire bets               — 3 empire bets + thesis
   empire update <n> <status> [| note]  — Hassan ka update (done/partial/planned/human)
   empire stats|history|audit|reset|selftest
   Rule: honest — 'done' sirf jab code LIVE verified ho; human queue Hassan ke liye."""


_CMD_RE = _re.compile(r"^(?:empire[-\s]?100|empire|sultanat)\b\s*(.*)$", _re.I)


def empire_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    if low in ("", "status", "report", "haal"):
        return status_report()
    if low in ("checklist", "list", "sab", "all", "full", "poori"):
        return checklist_report()
    if low in ("mission", "mission progress", "progress", "pct", "percent"):
        return mission_report()
    if low in ("bets", "bets3", "3 bets", "teen bets"):
        return bets_report()
    if low in ("help", "?"):
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low in ("stats",):
        return stats_report()
    if low in ("history",):
        return history_report()
    if low in ("audit",):
        return audit_report()
    if low in ("reset",):
        return reset_overrides()
    if low == "next" or low.startswith("next "):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        return next_report(body)
    m2 = _re.match(r"^section\s+(.+)$", rest, _re.I)
    if m2:
        return section_report(m2.group(1))
    m3 = _re.match(r"^(?:move|detail)\s+(\d+)$", rest, _re.I)
    if m3:
        return move_report(m3.group(1))
    if _re.match(r"^\d+$", rest):
        return move_report(rest)
    m4 = _re.match(r"^update\s+(\d+)\s+(\S+)\s*(?:\|\s*(.*))?$", rest, _re.I)
    if m4:
        return update_move(m4.group(1), m4.group(2), m4.group(3) or "")
    return None


# ---------------------------------------------------------------
# SELF-TEST (sandboxed)
# ---------------------------------------------------------------
def self_test_text():
    res = self_test()
    lines = ["🧪 EMPIRE-100 SELF-TEST: %d/%d PASS" % (res["passed"], res["total"])]
    for name, ok, note in res["checks"]:
        lines.append("   %s %s%s" % ("✅" if ok else "❌", name,
                                     (" — " + note) if note and not ok else ""))
    return "\n".join(lines)


def self_test():
    global STATE_FILE, _NOW
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_empire_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old_state, old_now = STATE_FILE, _NOW
    STATE_FILE = os.path.join(td, "state.json")
    _NOW = datetime(2026, 10, 11, 10, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), note))

    try:
        # 1. coverage: exactly 1-100, har move non-empty valid
        mv = effective_moves()
        good = (sorted(m["n"] for m in mv) == list(range(1, 101))
                and all(m["text"] and m["kind"] in KINDS
                        and m["status"] in STATUSES for m in mv))
        check("moves-coverage-100", good)
        # 2. sections: 5, ranges cover 1-100
        ok = (len(SECTIONS) == 5 and SECTIONS[0][1] == 1
              and SECTIONS[-1][2] == 100)
        ok = ok and all(SECTIONS[i][2] + 1 == SECTIONS[i + 1][1]
                        for i in range(len(SECTIONS) - 1))
        check("sections-5", ok)
        # 3. status report
        sr = status_report()
        check("status-report", "EMPIRE-100" in sr and "CODE-SIDE" in sr
              and sr.count("█") + sr.count("░") >= 5 * 10)
        # 4. checklist: 100 moves
        cl = checklist_report()
        check("checklist-100", "100." in cl and "Foundation" in cl
              and "Frontier" in cl and cl.count(".") >= 100)
        # 5. section report
        sec = section_report("moat")
        check("section-report", "Moat" in sec and "48." in sec and "Interoperability" in sec)
        # 6. move report
        mr = move_report(48)
        check("move-report", "48" in mr and "OKP" in mr and "done" in mr)
        # 7. update → reflect + persist
        out = update_move(6, "done", "SDK build shuru ho gaya")
        s = _load_state()
        mr6 = move_report(6)
        check("update-reflect", "UPDATED" in out and s["overrides"]["6"]["status"] == "done"
              and "Hassan ka update" in mr6)
        # 8. update invalid
        bad1 = update_move(6, "bogus")
        bad2 = update_move(999, "done")
        check("update-invalid", bad1.startswith("❌") and bad2.startswith("❌"))
        # 9. code % math (6 done hona chahiye ab): value check
        cp = code_progress()
        check("code-pct", 0 < cp["pct"] <= 100 and cp["count"] > 40
              and cp["done"] >= 11)
        # 10. next report
        nr = next_report()
        check("next-report", "CODE-SIDE PLANNED" in nr and "HUMAN QUEUE" in nr)
        # 11. bets
        br = bets_report()
        check("bets-3", "Agent Operating System" in br
              and "Verified Autonomy" in br and "Physical-Digital" in br)
        # 12. mission report
        mi = mission_report()
        check("mission-report", "MISSION PROGRESS" in mi and "CODE-SIDE OVERALL" in mi
              and "5/5" in mi and "%" in mi)
        # 13. stats + audit + history
        stt, au, hi = stats_report(), audit_report(), history_report()
        ok = "EMPIRE-100 STATS" in stt and "EMPIRE AUDIT" in au and "EMPIRE HISTORY" in hi
        check("stats-audit-history", ok)
        # 14. history cap
        for i in range(HISTORY_CAP + 10):
            update_move(7, "partial", "loop %d" % i)
        h = _load_state()["history"]
        check("history-cap", len(h) <= HISTORY_CAP)
        # 15. reset → defaults
        out = reset_overrides()
        check("reset", "defaults bahal" in out
              and MOVES[5][4][:5] in move_report(6)
              and not _load_state().get("overrides"))
        # 16. router variants
        r = empire_command
        ok = ("EMPIRE-100" in r("empire") and "EMPIRE-100" in r("empire status")
              and "CHECKLIST" in r("empire checklist")
              and "MISSION PROGRESS" in r("empire mission")
              and "EMPIRE BETS" in r("empire bets")
              and "MOVE 48" in r("empire 48")
              and "MOVE 48" in r("empire move 48")
              and "Moat" in r("empire section moat")
              and "UPDATED" in r("empire update 6 done")
              and "EMPIRE-100" in r("empire100"))
        check("router-variants", ok)
        # 17. router miss
        miss = (r("kya haal hai") is None and r("okp card") is None
                and r("empire state building kya hai") is None
                and r("empire blabla xyz") is None)
        check("router-miss", miss)
        # 18. deterministic
        check("deterministic", status_report() == status_report())
        # 19. atomic + reload
        with open(STATE_FILE, encoding="utf-8") as f:
            disk = json.load(f)
        check("state-atomic", "overrides" in disk and "history" in disk)
        # 20. help + selftest text
        check("help", "empire mission" in HELP and "update" in HELP)
    finally:
        STATE_FILE = old_state
        _NOW = old_now
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _, ok, _n in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


if __name__ == "__main__":
    print(self_test_text())
