# -*- coding: utf-8 -*-
"""OKTIMAS MIND v1.0 — leader ka dimmag (2026-12-02)

Kya hai: ek hi LLM se zyada samajhdar jawab nikalne ka engine — structured
soch (perspectives), mental models (leader/billionaire heuristics), self-
critique loop, past decisions se seekhna (decision journal + lessons), aur
retrieval (skills + memory hub se).

Modes: think | decide | plan | review | rank (prioritize) | brainstorm |
postmortem | journal | lessons | calibration | providers.

Pipeline (deep): frame -> retrieve (skills/memory/lessons) -> mental models
select -> perspectives (LLM x N) -> synthesize -> critique (revise x <=2) ->
journal. Har call injectable `llm` (tests mocked); LLM down ho to honest
skeleton (frame + models + sawal) deta hai — fake answer kabhi nahi.

Sach ki had (honesty rule): model ka raw IQ uski company set karti hai — ye
layer EK HI model se effective intelligence barhata hai (structure +
retrieval + verification + learning); kisi frontier model se "behtar" hone
ka claim sirf Real Benchmarks ke naape hue score par hoga, claim par nahi.

House pattern: stdlib-only, lazy, never-raises, redacted audit (super_guard
reuse), journal append-only.
"""
from __future__ import annotations

import json
import math
import os
import re
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

BASE = Path(__file__).resolve().parent.parent
VERSION = "1.0.0"

_LOCK = threading.RLock()

# ------------------------------------------------------------- paths
def journal_path() -> Path:
    v = os.environ.get("OKTIMAS_MIND_JOURNAL")
    return Path(v) if v else BASE / "brain" / "data" / "mind_journal.jsonl"


def audit_path() -> Path:
    v = os.environ.get("OKTIMAS_MIND_AUDIT")
    return Path(v) if v else BASE / "brain" / "data" / "mind_audit.jsonl"


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="mind", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass  # audit must never break the mind


def _journal_append(rec: Dict[str, Any]) -> bool:
    try:
        p = journal_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        with _LOCK:
            with open(p, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        return True
    except OSError:
        return False


def _journal_rows() -> List[Dict[str, Any]]:
    try:
        with open(journal_path(), "r", encoding="utf-8") as fh:
            lines = fh.readlines()[-2000:]
    except OSError:
        return []
    rows = []
    for raw in lines:
        try:
            r = json.loads(raw)
            if isinstance(r, dict):
                rows.append(r)
        except ValueError:
            continue
    return rows


# ------------------------------------------------------------- mental models
# (name, sawal/question, trigger keywords) — aam leader/billionaire heuristics,
# apne alfaaz mein; public ideas (Munger/Dalio/Thiel/Drucker-style).
MODELS: List[Dict[str, Any]] = [
    {"name": "first-principles", "q": "Sach kya hai? Assumptions tor kar bunyaad se socho: yahan fundamental truth kya hai?",
     "tr": "fundamental assumption bunyad asal why kyun kaise kaam mechanics physics"},
    {"name": "inversion", "q": "Ulti soch: fail kya guarantee karega? Woh har cheez se bacho.",
     "tr": "fail risk avoid khatra bachao mistake problem galti"},
    {"name": "second-order", "q": "Iska agla asar kya hoga? Aur us asar ka asar? (And then what?)",
     "tr": "consequence asar impact baad future reaction ripple"},
    {"name": "opportunity-cost", "q": "Is par waqt/paisa lagane se kya KHO rahe ho? Best alternative kya thi?",
     "tr": "waqt time paisa budget choice alternative trade tradeoff"},
    {"name": "asymmetry", "q": "Upside unlimited hai aur downside limited? Asymmetric bet hi lo (limited loss, open gain).",
     "tr": "bet upside downside loss gain profit risk reward"},
    {"name": "margin-of-safety", "q": "Sab se bura estimate bhi ghalat nikle to bhi bach jaaon? Buffer rakho.",
     "tr": "buffer safety bura worst cushion reserve margin risk"},
    {"name": "compounding", "q": "Ye kaam roz/thora-thora karke waqt ke sath kitna bara banega? Compound karta hai?",
     "tr": "compound rozana habit daily growth darakht tree interest skill"},
    {"name": "80-20", "q": "Kaunse 20% kaam 80% natija de rahe hain? Baqi kaat do.",
     "tr": "prioritize tarjeeh focus kam kaam important urgent pareto"},
    {"name": "bottleneck", "q": "Poore system ki speed ek hi jagah rok rahi hai? Woh kholo, baqi baad mein.",
     "tr": "bottleneck slow rukawat constraint speed throughput block"},
    {"name": "feedback-loop", "q": "System mein loop kahan hai — reinforce (bara hota jaye) ya balance (ruk jaye)?",
     "tr": "loop system cycle viral network effect growth stall"},
    {"name": "incentives", "q": "Har shakhs ka asli faida kahan hai? Incentive samajh lo, baat nahi.",
     "tr": "incentive faida motive motivation partner competitor customer team"},
    {"name": "circle-of-competence", "q": "Kya ye meri samajh ke circle ke andar hai? Bahar ho to seekho ya tajurbe-kaar se poocho.",
     "tr": "samajh understand expert tajurba experience seekhna learn domain"},
    {"name": "reversibility", "q": "Ye Type-1 (wapas ho sakta) ya Type-2 (ek dafa) decision hai? Type-2 par waqt do.",
     "tr": "reversible undo wapas one-way door irreversible decision faisla"},
    {"name": "pre-mortem", "q": "Maan lo 6 mahine baad ye fail ho gaya — kya hua hoga? Ab se bacho.",
     "tr": "premortem plan project launch shuru risk plan start"},
    {"name": "ten-ten-ten", "q": "Ye faisla 10 minute / 10 mahine / 10 saal baad kaisa lagega?",
     "tr": "regret pachtawa emotion jaldi urgent gussa time short long"},
    {"name": "base-rates", "q": "Aise decisions ka aam (outside-view) natija kya hota hai? Apni khush-fehmi nahi, base rate dekho.",
     "tr": "chance probability imkan average typical data trend history"},
    {"name": "expected-value", "q": "Har option ka EV nikalo: (chance x faida) - (chance x nuksan).",
     "tr": "ev expected value calculate hisab math paisa invest"},
    {"name": "barbell", "q": "Extreme-safe + chhote high-risk bets; beech ka bhoola-hua middle mat lo.",
     "tr": "portfolio invest risk safe aggressive balanced mix"},
    {"name": "via-negativa", "q": "Kya KATNA (kharch, feature, log, khabar) behtar banaye ga? Kam karna bhi jawab hai.",
     "tr": "remove hatao kam cut simplify chhota less feature kharch"},
    {"name": "leverage", "q": "Code / media / capital / log — kis leverage se ye 10x banta hai bina 10x mehnat?",
     "tr": "leverage scale 10x automation code media team hire log"},
    {"name": "moat", "q": "Koi mujhe copy karna chahay to kya roke ga? Moat (brand/data/network/cost) kya hai?",
     "tr": "moat copy competition competitor muqabla protect defence brand"},
    {"name": "distribution", "q": "Product achha kaafi nahi — kaun tak POHANCHEGA? Pehle distribution socho.",
     "tr": "marketing distribution audience log customers bikwao reach share"},
    {"name": "unit-economics", "q": "Ek unit par kitna bachta hai (margin)? Scale par ye + hota ya -?",
     "tr": "margin unit cost price profit har ek sale cac ltv"},
    {"name": "working-backwards", "q": "Aakhir se shuru karo: user ko kya chahiye, phir wahan pahunchne ka raasta.",
     "tr": "user customer goal manzil requirement need chahiye product"},
    {"name": "mvp-iterate", "q": "Sab se chhota testable version kya hai? Chhota banao, naapo, sudharo.",
     "tr": "mvp prototype demo test version iterate jaldi launch small"},
    {"name": "measure-what-matters", "q": "Kaunsa EK number batayega ke kaam ho raha hai? Woh naapo.",
     "tr": "metric measure naap kpi number target progress goal"},
    {"name": "one-thing", "q": "Aaj ka WOH EK kaam jo sab kuch aage barha de? Woh pehle.",
     "tr": "focus ek aaj today priority pehle first important"},
    {"name": "reputation", "q": "Izzat compound karti hai; aik jhoot reset kar deta hai. Sach + bharosa sab se bara asset.",
     "tr": "trust bharosa izzat reputation sach honest lie jhoot brand"},
    {"name": "amanah", "q": "Ye halal/amana hai? Logon se dhoka ya nuksan kahin to nahi? ALLAH dekh raha hai.",
     "tr": "halal haram amanah ethics imandari honest dhoka cheat allah"},
    {"name": "antifragile", "q": "Bechaini (volatility) se ye mazboot ho jata hai ya tootta hai? Stress se faida karo.",
     "tr": "stress shock crisis downturn mushkil volatility chaos survive"},
    {"name": "optionality", "q": "Ye raasta aage ki choices KHOolta hai ya band karta hai? Zyada options = zyada ameer.",
     "tr": "option choice raasta path flexibility lock band future"},
    {"name": "delegation", "q": "Ye kisi aur (agent/log/tool) se behtar ho sakta hai? Apna waqt sirf apni khaas cheez ke liye.",
     "tr": "delegate kaam kisi aur agent hire outsource time valuable"},
    {"name": "anti-goal", "q": "Kya NAHI chahiye? Anti-goals likho — un se bachna goals se aasan hota hai.",
     "tr": "anti goal nahi avoid scope creep feature bloat boundary"},
    {"name": "scenario-plan", "q": "3 haalat: best/base/worst — har ek mein kya karna hoga? Pehle se socho.",
     "tr": "scenario haalat future uncertainty market crash boom forecast"},
    {"name": "second-quest", "q": "Ye pehli dafa ka muqabla hai ya dobara wahi laRai? Second quest aam tor par haar hai.",
     "tr": "repeat copy same dobara competitor already exist exist"},
    # --- Wave-3 (2026-12-04): 36 -> 60 mental models ---
    {"name": "five-whys", "q": "Wajah ki wajah ki wajah kya hai? 5 dafa 'kyun' poocho — root cause tak.",
     "tr": "kyun why root wajah asli cause problem debugging"},
    {"name": "steelman", "q": "Ulta raay ka sab se MAZBOOT version likho, phir us se muqabla karo — strawman nahi.",
     "tr": "opposite ulta raay argument debate muqabla disagree dushman"},
    {"name": "sunk-cost", "q": "Jo kharch ho gaya wo wapas nahi — ab aage kya behtar hai, bas wohi dekho.",
     "tr": "past guzra kharcha waste ruksat abandon chhorna pachtawa"},
    {"name": "parkinson-law", "q": "Kaam waqt ko bhar deta hai — chhota deadline do, kaam chhota ho jata hai.",
     "tr": "waqt time deadline limit kaam slow der lagta"},
    {"name": "critical-mass", "q": "Kis nukta (threshold) ke baad ye khud-ba-khud chalne lagta hai? Pehle wahan pahuncho.",
     "tr": "threshold critical mass nukta momentum viral break-even"},
    {"name": "de-risk-first", "q": "Sab se bada risk pehle TEST karo — baqi kaam uske baad.",
     "tr": "risk test pehle prototype validate sabse bara khatra proof"},
    {"name": "show-dont-tell", "q": "Daawa nahi, DEMO. Chalta hua saboot hi sab se bara jhoot-tor hai.",
     "tr": "demo proof saboot chalao dikhao daawa claim outcome"},
    {"name": "checklist", "q": "Ye repeat kaam hai? Checklist banao — dimmag bhoolta hai, list nahi.",
     "tr": "checklist list repeat routine bhoolna forget steps dhyan"},
    {"name": "kaizen", "q": "Roz 1% behtar — chhota sudhaar jo rukta nahi, bara ho jata hai.",
     "tr": "roz daily chhota small improve sudhaar behtar better"},
    {"name": "job-to-be-done", "q": "User product nahi KAAM 'hire' karta hai — us kaam ko pehchano.",
     "tr": "user kaam job need zarurat hire problem solve customer"},
    {"name": "edge-cases", "q": "Kinare kya hain: khali, zero, bohat bara, bohat chhota, ghair-mutaliq? Wohi tootein ge.",
     "tr": "kinara edge case empty khali zero bara chhota limit"},
    {"name": "redundancy", "q": "Ek hi point sab kuch roke to? Backup / duplicate path rakho — single point of failure khatam.",
     "tr": "backup duplicate redundant fail tootna single point failure"},
    {"name": "signal-vs-noise", "q": "Data mein asli SIGNAL kya hai aur shor (noise) kya? Shor par faisla na karo.",
     "tr": "signal noise shor data trend random asli sach khabar"},
    {"name": "cobra-effect", "q": "Kya ye incentive ULTA asar de sakta hai (log system ko hee game karein)?",
     "tr": "incentive ulta perverse game cheep backfire asar nuksan"},
    {"name": "taste", "q": "Ye ACHHA lagta hai? Detail par nazar daalo — quality ki nazar quality seekhti hai.",
     "tr": "quality achha taste detail finish polish sundar aesthetic"},
    {"name": "storytelling", "q": "Ye sach hai, magar kahani kya hai? Log facts se nahi, narrative se hiltay hain.",
     "tr": "kahani story narrative pitch share presentation log audience"},
    {"name": "reframing", "q": "Sawal hi ghalt ho sakta hai? Behtar sawal dhoondo — jawab badal jayega.",
     "tr": "sawal question frame reframe angle nazar naya hal"},
    {"name": "timebox", "q": "Is kaam ke liye FIXED waqt do — limit ke baad ruk jao ya scope ghat do.",
     "tr": "waqt time limit box fixed block ruk jao scope"},
    {"name": "flywheel", "q": "Kya output wapas input ban jata hai (self-feeding)? Flywheel ek dafa ghooma to bhaarta hai.",
     "tr": "flywheel chakkar momentum self feeding wheel output input"},
    {"name": "trust-but-verify", "q": "Bharosa karo magar VERIFY karo — agent/report/jawab par andha bharosa nahi.",
     "tr": "bharosa trust verify check saboot tasdeeq confirm audit"},
    {"name": "zero-trust", "q": "Koi cheez default trusted nahi (file/URL/tool-output) — saboot ke bina andar nahi.",
     "tr": "untrusted saboot zero trust security injection verify gate"},
    {"name": "defense-in-depth", "q": "Ek suraksha kaafi nahi — layers rakho (validate + guard + audit + refuse).",
     "tr": "layers suraksha security guard validation audit defense safety"},
    {"name": "blast-radius", "q": "Agar ye ghalat hua to kitna phailta? Radius chhota rakho: chhota test, undo path, limit.",
     "tr": "blast radius khatra phailna limit undo delete destructive"},
    {"name": "guardrails", "q": "Tez chalne se pehle rail lagao — phir tez bhaagna safe hai.",
     "tr": "rail guardrail speed tez safe limit pehle protection brake"},
    {"name": "war-gaming", "q": "Dushman/muqabil ki nazar se game khelo: wo pehla kadam kya uthayega? Pehle se tayyar raho.",
     "tr": "dushman rival opponent muqabil war game attack plan khatra"},
]

_DEFAULT_MODELS = ("first-principles", "second-order", "base-rates",
                   "opportunity-cost", "pre-mortem")


def _tokens(text: str) -> List[str]:
    return [t for t in re.findall(r"[^\W_]+", (text or "").casefold())
            if len(t) > 2]


def select_models(question: str, mode: str = "think", k: int = 5
                  ) -> List[Dict[str, Any]]:
    """Question ke keywords se 4-6 mental models (deterministic)."""
    toks = set(_tokens(question))
    scored = []
    for m in MODELS:
        hits = sum(1 for w in m["tr"].split() if any(
            t == w or (len(w) >= 4 and len(t) >= 4 and (t[:4] == w[:4]))
            for t in toks))
        if hits:
            scored.append((hits, m["name"]))
    scored.sort(reverse=True)
    names = [n for _s, n in scored[:k]]
    if mode == "decide" and "reversibility" not in names:
        names.append("reversibility")
    if not names:
        names = list(_DEFAULT_MODELS)
    return [m for m in MODELS if m["name"] in names][:k]


# ------------------------------------------------------------- perspectives
# mode -> [(perspective, instruction)] — har perspective ek LLM call.
PERSPECTIVES: Dict[str, List[tuple]] = {
    "think": [
        ("first_principles", "Is masle ki bunyaadi sach (first principles) kya hain? Assumptions alag karo."),
        ("second_order", "Is faislon ke second-order asar kya honge? (and then what?)"),
        ("inversion", "Fail hone ka sab se yaqeeni tareeqa kya hai? Woh avoid kaise ho?"),
        ("probabilistic", "Imkanat (base rates, ranges) kya hain? Kya pata nahi?"),
        ("incentives", "Shamil logon/agents ke incentives kya hain?"),
        ("long_term", "10 mahine / 10 saal baad ye kaisa lagega? Compound kya hoga?"),
    ],
    "decide": [
        ("options_ev", "Mumkin options + har ek ka expected value (chance x faida - chance x nuksan) nikalo."),
        ("risk_premortem", "Pre-mortem: 6 mahine baad fail hua to kya hua hoga? Sab se bara khatra?"),
        ("inversion", "Kya decision 100% ghalat sabit kar dega? Woh se bacho."),
        ("opportunity_cost", "Har option ka opportunity cost kya hai?"),
        ("reversibility", "Kaunsa option wapas liya ja sakta hai? Type-2 (one-way) kya hai?"),
        ("amanah", "Kya ye halal/imandari ke andar hai? Kisi ka nuksan to nahi?"),
    ],
    "plan": [
        ("decompose", "Goal ko milestones mein todo — har milestone ka clear success criterion."),
        ("bottleneck", "Sab se pehla bottleneck/dependency kya hai?"),
        ("leverage", "Kaunsa step automate/delegate/leverage se 10x ho sakta hai?"),
        ("risk_buffer", "Kahan buffer/chalta-firta plan chahiye? Kya re-plan trigger hoga?"),
        ("first_action", "Aaj ka pehla concrete qadam (30 min ke andar) kya hai?"),
        ("success_metrics", "Kaam ho jane ka measure (number) kya hoga?"),
    ],
    "review": [
        ("strengths", "Sab se mazboot hisse kya hain (saboot ke sath)?"),
        ("weaknesses", "Sab se kamzor hisse? Kahan logic soorakh hai?"),
        ("blind_spots", "Kya nazar andaz hua? Kya sawal nahi poocha gaya?"),
        ("expert_add", "Is field ka top expert kya add karta?"),
        ("verdict", "Verdict: pass/revise + score 0-100 + ek line wajah."),
    ],
    "rank": [
        ("impact", "Har item ka asli asar (impact) kya hai?"),
        ("effort", "Har item ka kharcha (waqt/paisa) kya hai?"),
        ("compounding", "Kaunsa item compound karta hai (aage barhta rahega)?"),
        ("sequence", "Tarteeb kya ho — pehle kya, baad mein kya?"),
    ],
    "brainstorm": [
        ("divergent", "Alag-alag categories se 8+ ideas ( obvious se ajeeb tak)."),
        ("constraints", "Agar paisa/waqt/log ki koi limit na hoti to kya karte?"),
        ("adjacent", "Doosri fields (gaming, finance, science) se kya copy ho sakta hai?"),
        ("converge", "In ideas mein se 3 sab se promising — kyun?"),
    ],
    "postmortem": [
        ("what_happened", "Kya hua (facts, bina story ke)?"),
        ("why", "5-whys: asli wajah kya thi?"),
        ("lesson", "Agli dafa kya alag karna hai? (lesson, one line)"),
        ("should_change", "Kya habit/system badalna chahiye?"),
    ],
}


def _frame(question: str) -> Dict[str, Any]:
    """Masla frame karo: domain, keywords, tarjeehi models."""
    domain = ""
    try:
        from brain.skill_matrix import detect_domain
        d = detect_domain(question)
        if isinstance(d, dict):
            domain = str(d.get("domain") or d.get("title") or "")
        elif isinstance(d, str):
            domain = d
    except Exception:
        domain = ""
    return {"question": question, "domain": domain,
            "models": [m["name"] for m in select_models(question)]}


def _retrieve(question: str) -> Dict[str, Any]:
    """Skills + memory + lessons (sab guarded, kuch fail ho to skip).
    OKTIMAS_MIND_RETRIEVE=0 se band (tests / full-offline)."""
    out = {"skills": [], "memories": [], "lessons": []}
    if os.environ.get("OKTIMAS_MIND_RETRIEVE", "1").strip() == "0":
        return out
    try:
        from brain import skill_hub as sh
        p = sh.pick(question)
        if p and (p["likely"] or p["confident"]) and p["risk"] != "unsafe":
            rec = sh._resolve(p["sid"])
            if rec is not None:
                out["skills"] = [{"name": rec["name"],
                                  "directive": sh.directive(rec, "summary")[:1600]}]
    except Exception:
        pass
    try:
        from brain import memory_hub as mh
        r = mh.recall(question, k=4)
        out["memories"] = [{"text": h["text"][:200], "score": h["score"]}
                           for h in r["hits"]]
    except Exception:
        pass
    try:
        out["lessons"] = lessons(question, k=3)
    except Exception:
        pass
    return out


def _llm_json(prompt: str, llm: Optional[Callable[..., Any]],
              json_mode: bool = True) -> Optional[Any]:
    """Ek LLM call (injectable). Fail → None. Kabhi raise nahi."""
    try:
        if llm is not None:
            out = llm(prompt, json_mode=json_mode)
        else:
            from brain.universal_llm import universal_llm
            out = universal_llm.ask(prompt, json_mode=json_mode)
    except Exception:
        return None
    if out is None:
        return None
    if isinstance(out, str):
        try:
            from brain.universal_llm import universal_llm as _u
            return _u._parse_json(out)
        except Exception:
            return {"answer": out}
    return out


def _perspective_prompt(question: str, mode: str, name: str, instr: str,
                        models: List[Dict[str, Any]], ctx: Dict[str, Any]) -> str:
    model_q = ""
    for m in models:
        if m["name"].replace("-", "_") == name or m["name"] == name:
            model_q = "\nMental model: " + m["q"]
            break
    skill_txt = ""
    if ctx.get("skills"):
        skill_txt = "\nRelevant playbook:\n" + ctx["skills"][0]["directive"][:1200]
    mem_txt = ""
    if ctx.get("memories"):
        mem_txt = "\nPichli yaad:\n" + "\n".join(
            "- " + m["text"] for m in ctx["memories"][:3])
    les_txt = ""
    if ctx.get("lessons"):
        les_txt = "\nPichle lessons:\n" + "\n".join(
            "- " + str(l.get("lesson"))[:140] for l in ctx["lessons"])
    return ("Tum OKTIMAS ho — Hassan (13-14 saal) ka AI dost. Soch: "
            "imandari, sach, bina hype. Roman Urdu + English mix, short.\n\n"
            "MODE: %s | PERSPECTIVE: %s\nINSTRUCTION: %s%s\n\n"
            "QUESTION: %s%s%s%s\n\n"
            "Sirf JSON do: {\"points\": [\"...\"], \"top_concern\": \"...\"} "
            "(points: 2-4 chhote sach) — koi bahar ki baat nahi."
            % (mode, name, instr, model_q, question, skill_txt, mem_txt,
               les_txt))


def _synth_prompt(question: str, mode: str, parts: List[Dict[str, Any]],
                  models: List[Dict[str, Any]], ctx: Dict[str, Any],
                  critique: str = "") -> str:
    body = []
    for p in parts:
        pts = "; ".join(str(x)[:220] for x in (p.get("points") or [])[:4])
        body.append("- %s: %s | concern: %s" % (
            p.get("_name", "?"), pts, str(p.get("top_concern", ""))[:160]))
    model_names = ", ".join(m["name"] for m in models)
    mem_txt = "\n".join("- " + m["text"] for m in (ctx.get("memories") or [])[:4])
    les_txt = "\n".join("- " + str(l.get("lesson"))[:140]
                        for l in (ctx.get("lessons") or [])[:3])
    crit = ("\n\nCRITIQUE (pehli draft par — in galtiyon ka theek karo):\n%s"
            % critique) if critique else ""
    schemas = {
        "think": ('{"bottom_line": "...", "key_points": ["..."], "recommendation": '
                  '"...", "confidence": 0-100, "risks": ["..."], "next_action": "...", '
                  '"assumptions": ["..."], "open_questions": ["..."]}'),
        "decide": ('{"bottom_line": "...", "options": [{"name": "...", "ev": "...", '
                   '"pros": ["..."], "cons": ["..."]}], "recommendation": "...", '
                   '"confidence": 0-100, "biggest_risk": "...", "premortem": "...", '
                   '"next_action": "...", "what_would_change_my_mind": "..."}'),
        "plan": ('{"goal": "...", "milestones": [{"name": "...", "steps": ["..."], '
                 '"success": "..."}], "first_action": "...", "risks": ["..."], '
                 '"measure": "..."}'),
        "review": ('{"strengths": ["..."], "weaknesses": ["..."], "blind_spots": '
                   '["..."], "verdict": "pass|revise", "score": 0-100, "note": "..."}'),
        "rank": ('{"ranked": [{"item": "...", "impact": "high|mid|low", "effort": '
                 '"low|mid|high", "why": "..."}], "first": "...", "note": "..."}'),
        "brainstorm": ('{"ideas": ["..."], "top_3": ["..."], "why": "..."}'),
        "postmortem": ('{"what_happened": "...", "root_cause": "...", "lesson": "...", '
                       '"should_change": "..."}'),
    }
    schema = schemas.get(mode, schemas["think"])
    return ("Tum OKTIMAS ke MIND ho — Hassan ka dost + strategic advisor. "
            "Imandari, sach, bina hype; numbers jahan mumkin. Roman Urdu + "
            "English mix, short aur seedha.\n\n"
            "MODE: %s\nQUESTION: %s\n\nMENTAL MODELS (in par socho): %s\n\n"
            "PERSPECTIVES:\n%s\n%s%s%s\n\n"
            "Sirf JSON do (%s) — koi extra text nahi."
            % (mode, question, model_names, "\n".join(body),
               ("\nPICHLI YAAD:\n" + mem_txt) if mem_txt else "",
               ("\nPICHLE LESSONS:\n" + les_txt) if les_txt else "",
               crit, schema))


# ------------------------------------------------------------- main think
def think(question: str, mode: str = "think", depth: str = "deep",
          llm: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """Structured soch: perspectives -> synthesize -> critique -> journal.
    LLM down ho to honest skeleton (koi fake answer nahi). Never raises."""
    mode = str(mode or "think").strip().casefold()
    if mode not in PERSPECTIVES and mode != "think":
        mode = "think"
    question = str(question or "").strip()
    if not question:
        return {"ok": False, "error": "sawal khaali"}
    depth = str(depth or "deep").strip().casefold()
    frame = _frame(question)
    ctx = _retrieve(question)
    models = [m for m in MODELS if m["name"] in frame["models"]]

    per_mode = PERSPECTIVES.get(mode, PERSPECTIVES["think"])
    if depth == "fast":
        per_mode = per_mode[:3]

    parts: List[Dict[str, Any]] = []
    for name, instr in per_mode:
        out = _llm_json(_perspective_prompt(question, mode, name, instr,
                                            models, ctx), llm)
        if isinstance(out, dict):
            out["_name"] = name
            parts.append(out)
    if not parts:
        # LLM down — honest skeleton (fake answer nahi)
        skeleton = {
            "ok": True, "skeleton": True,
            "frame": frame, "models": models,
            "lessons": ctx.get("lessons", []),
            "memories": ctx.get("memories", []),
            "note": "LLM down — sirf frame + mental models + sawal diya; "
                    "jawab generate nahi hua.",
        }
        return skeleton

    synth = _llm_json(_synth_prompt(question, mode, parts, models, ctx), llm)
    critique = ""
    if depth == "deep":
        crit_prompt = (
            "Tum OKTIMAS ka harsh reviewer ho. Is answer par galtiyan, "
            "unsupported claims, blind spots, overconfidence dhoondo:\n\n"
            "QUESTION: %s\n\nANSWER: %s\n\nSirf JSON: {\"verdict\": "
            "\"pass|revise\", \"issues\": [\"...\"]}" % (
                question, json.dumps(synth, ensure_ascii=False)[:4000]))
        crit = _llm_json(crit_prompt, llm)
        if isinstance(crit, dict) and str(crit.get("verdict", "")).casefold() \
                == "revise" and crit.get("issues"):
            critique = "; ".join(str(x)[:160]
                                 for x in (crit["issues"] or [])[:5])
            synth = _llm_json(_synth_prompt(question, mode, parts, models,
                                            ctx, critique=critique), llm)
    if not isinstance(synth, dict):
        synth = {"answer": str(synth)}

    synth["ok"] = True
    synth["mode"] = mode
    synth["models_used"] = [m["name"] for m in models]
    synth["perspectives"] = [p.get("_name") for p in parts]
    synth["critiqued"] = bool(critique)
    if mode in ("decide", "plan"):
        did = "mind-%s-%d" % (time.strftime("%Y%m%d"), int(time.time()))
        rec = {"id": did, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                              time.gmtime()),
               "mode": mode, "question": question[:300],
               "recommendation": str(synth.get("recommendation")
                                     or synth.get("goal") or "")[:300],
               "confidence": synth.get("confidence"), "outcome": None,
               "lesson": None, "critiqued": bool(critique)}
        _journal_append(rec)
        synth["decision_id"] = did
    _audit(mode, {"question": question[:120], "depth": depth},
           detail="models=%s" % ",".join(m["name"] for m in models))
    return synth


# ------------------------------------------------------------- journal
def decide(question: str, **kw: Any) -> Dict[str, Any]:
    """Convenience: think(mode='decide')."""
    return think(question, mode="decide", **kw)


def plan(question: str, **kw: Any) -> Dict[str, Any]:
    """Convenience: think(mode='plan')."""
    return think(question, mode="plan", **kw)


def review(text: str, **kw: Any) -> Dict[str, Any]:
    """Convenience: think(mode='review')."""
    return think(text, mode="review", **kw)


def rank(items: str, **kw: Any) -> Dict[str, Any]:
    """Convenience: think(mode='rank')."""
    return think(items, mode="rank", **kw)


def brainstorm(topic: str, **kw: Any) -> Dict[str, Any]:
    """Convenience: think(mode='brainstorm')."""
    return think(topic, mode="brainstorm", **kw)


def journal_list(limit: int = 20) -> List[Dict[str, Any]]:
    return _journal_rows()[-max(1, min(100, int(limit))):][::-1]


def lessons(query: str = "", k: int = 3) -> List[Dict[str, Any]]:
    """Pichle outcomes ke lessons — query se similar (BM25-lite)."""
    q = set(_tokens(query))
    scored = []
    for r in _journal_rows():
        if not r.get("lesson"):
            continue
        toks = set(_tokens(str(r.get("lesson")) + " "
                           + str(r.get("question", ""))))
        ov = len(q & toks) if q else 1
        if ov > 0:
            scored.append((ov, r))
    scored.sort(key=lambda x: -x[0])
    return [{"lesson": str(r["lesson"])[:200],
             "question": str(r.get("question", ""))[:120],
             "outcome": str(r.get("outcome") or "")[:120]}
            for _s, r in scored[:max(1, min(10, int(k)))]]


def calibration() -> Dict[str, Any]:
    """Confidence vs outcome — kitna bharosa sach nikla (brier-lite)."""
    rows = [r for r in _journal_rows() if r.get("outcome") is not None
            and isinstance(r.get("confidence"), (int, float))]
    if not rows:
        return {"rated": 0, "note": "abhi koi rated decision nahi — "
                "'mind postmortem <id> <natija>' se rate karo"}
    brier, good = 0.0, 0
    for r in rows:
        ok = 1.0 if str(r["outcome"]).strip().casefold() in (
            "ok", "success", "sahi", "true", "ho gaya", "achha") else 0.0
        c = max(0.0, min(1.0, float(r["confidence"]) / 100.0
                         if r["confidence"] > 1 else r["confidence"]))
        brier += (c - ok) ** 2
        if (ok == 1.0) == (c >= 0.6):
            good += 1
    return {"rated": len(rows),
            "brier": round(brier / len(rows), 3),
            "calibrated_calls": "%d/%d" % (good, len(rows))}


def postmortem(decision_id: str, outcome: str,
               llm: Optional[Callable[..., Any]] = None) -> Dict[str, Any]:
    """Decision rate karo: outcome likho, lesson niklo, journal update."""
    did = str(decision_id or "").strip()
    out = str(outcome or "").strip()
    if not did or not out:
        return {"ok": False, "error": "decision id + outcome chahiye"}
    rows = _journal_rows()
    target = None
    for r in rows:
        if str(r.get("id")) == did:
            target = r
            break
    if target is None:
        return {"ok": False, "error": "decision '%s' journal mein nahi" % did}
    prompt = ("Tum OKTIMAS ke MIND ho. Ye faisla tha:\n%s\nNatija: %s\n"
              "5-whys se asli wajah + one-line lesson nikalo. Sirf JSON: "
              "{\"root_cause\": \"...\", \"lesson\": \"...\", "
              "\"should_change\": \"...\"}"
              % (json.dumps(target, ensure_ascii=False)[:1500], out[:300]))
    parsed = _llm_json(prompt, llm) or {}
    lesson = str(parsed.get("lesson") or out)[:200]
    target["outcome"] = out[:200]
    target["lesson"] = lesson
    target["postmortem"] = {"root_cause": str(parsed.get("root_cause", ""))[:200],
                            "should_change": str(parsed.get("should_change", ""))[:200],
                            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                time.gmtime())}
    # append-only: updated record naya row hai (purana row na chheda)
    _journal_append(target)
    _audit("postmortem", {"decision": did, "outcome": out[:80]})
    return {"ok": True, "decision": did, "lesson": lesson}


# ------------------------------------------------------------- views
def _render(r: Dict[str, Any]) -> str:
    """Mind ka jawab -> Roman Urdu view (readable)."""
    if not r.get("ok"):
        return "❌ %s" % r.get("error", "mind fail")
    if r.get("skeleton"):
        lines = ["🧠 MIND — LLM down hai, sirf framework de raha hoon:",
                 "  Sawal: %s" % r["frame"]["question"][:140]]
        if r["frame"].get("domain"):
            lines.append("  Domain: %s" % r["frame"]["domain"])
        lines.append("  Mental models:")
        for m in r["models"]:
            lines.append("    • %s — %s" % (m["name"], m["q"][:90]))
        return "\n".join(lines)
    mode = r.get("mode", "think")
    lines = ["🧠 MIND [%s]%s" % (mode, " (critiqued)" if r.get("critiqued") else "")]
    for key, label in (("bottom_line", "Bottom line"), ("goal", "Goal"),
                       ("what_happened", "Kya hua"), ("root_cause", "Asli wajah")):
        if r.get(key):
            lines.append("  %s: %s" % (label, str(r[key])[:240]))
    for o in (r.get("options") or [])[:4]:
        if isinstance(o, dict):
            lines.append("  ◆ %s — EV: %s | +: %s | -: %s" % (
                o.get("name", "?"), str(o.get("ev", "?"))[:40],
                "; ".join(str(x)[:60] for x in (o.get("pros") or [])[:2]),
                "; ".join(str(x)[:60] for x in (o.get("cons") or [])[:2])))
    for m in (r.get("milestones") or [])[:5]:
        if isinstance(m, dict):
            lines.append("  ◆ %s → %s (success: %s)" % (
                m.get("name", "?"), "; ".join(str(x)[:50]
                                              for x in (m.get("steps") or [])[:2]),
                str(m.get("success", ""))[:60]))
    for item in (r.get("ranked") or [])[:6]:
        if isinstance(item, dict):
            lines.append("  %d. %s [impact %s, effort %s] — %s" % (
                len(lines) - 0, item.get("item", "?")[:60],
                item.get("impact", "?"), item.get("effort", "?"),
                str(item.get("why", ""))[:70]))
    if r.get("ideas"):
        for i, idea in enumerate(r["ideas"][:6], 1):
            lines.append("  %d. %s" % (i, str(idea)[:80]))
    if r.get("recommendation"):
        lines.append("  ✅ Recommendation: %s" % str(r["recommendation"])[:240])
    if r.get("confidence") is not None:
        lines.append("  Confidence: %s%%" % r["confidence"])
    for key, label in (("biggest_risk", "Sab se bara risk"),
                       ("premortem", "Pre-mortem"), ("first_action", "Pehla qadam"),
                       ("measure", "Measure"), ("lesson", "Lesson"),
                       ("should_change", "Badalna chahiye"),
                       ("next_action", "Agla qadam"),
                       ("what_would_change_my_mind", "Mind badlega agar")):
        if r.get(key):
            lines.append("  %s: %s" % (label, str(r[key])[:200]))
    for key, label in (("key_points", "Key points"), ("risks", "Risks"),
                       ("assumptions", "Assumptions"),
                       ("open_questions", "Khule sawal"),
                       ("strengths", "Mazboot"), ("weaknesses", "Kamzor"),
                       ("blind_spots", "Blind spots")):
        for item in (r.get(key) or [])[:4]:
            lines.append("  • %s" % str(item)[:150])
    if r.get("top_3"):
        for i, t in enumerate(r["top_3"][:3], 1):
            lines.append("  ★ %d. %s" % (i, str(t)[:100]))
    if r.get("decision_id"):
        lines.append("  (journal: %s — baad mein 'mind postmortem %s <natija>')"
                     % (r["decision_id"], r["decision_id"]))
    if r.get("models_used"):
        lines.append("  models: %s" % ", ".join(r["models_used"][:6]))
    return "\n".join(lines)


def check_view() -> str:
    try:
        n = len(_journal_rows())
        return ("🧠 OKTIMAS MIND v%s — leader ka dimmag\n"
                "   mind <sawal> | mind decide <faisla> | mind plan <goal> | "
                "mind review <text>\n"
                "   mind rank <items> | mind brainstorm <topic> | mind journal | "
                "mind lessons\n"
                "   mind postmortem <id> <natija> | mind calibration | mind providers\n"
                "   journal: %d entries" % (VERSION, n))
    except Exception as e:  # noqa: BLE001
        return "❌ mind: %s" % e


def providers_view() -> str:
    """LLM chain ka health — sab se strong model kaunsa available hai."""
    try:
        from brain.universal_llm import universal_llm as u
        return str(u.health_report())
    except Exception as e:  # noqa: BLE001
        return "❌ providers: %s" % e


# ------------------------------------------------------------- tool
def tool_mind(op: str = "think", question: str = "", mode: str = "",
              depth: str = "deep", text: str = "", items: str = "",
              decision_id: str = "", outcome: str = "", confirm: str = ""
              ) -> str:
    """Registry tool `mind` — never raises."""
    o = str(op or "think").strip().casefold()
    q = str(question or "").strip()
    try:
        if o in ("help", "check", "status"):
            return check_view()
        if o in ("think", "soch"):
            return _render(think(q or text, mode=mode or "think", depth=depth))
        if o == "decide":
            return _render(think(q or text, mode="decide", depth=depth))
        if o == "plan":
            return _render(think(q or text, mode="plan", depth=depth))
        if o in ("review", "critique"):
            return _render(think(text or q, mode="review", depth=depth))
        if o in ("rank", "prioritize"):
            return _render(think(items or q, mode="rank", depth=depth))
        if o == "brainstorm":
            return _render(think(q or text, mode="brainstorm", depth=depth))
        if o == "journal":
            rows = journal_list(limit=20)
            if not rows:
                return "🧠 journal khaali — 'mind decide/plan' se entries banti hain"
            return "\n".join(
                ["🧠 JOURNAL (%d):" % len(rows)]
                + ["  %s [%s] %s → %s (conf %s)" % (
                    r.get("id"), r.get("mode"), str(r.get("question", ""))[:80],
                    str(r.get("recommendation", ""))[:80],
                    r.get("confidence")) for r in rows])
        if o == "lessons":
            ls = lessons(q, k=5)
            if not ls:
                return "🧠 abhi koi lesson nahi (postmortem ke baad banti hain)"
            return "\n".join(
                ["🧠 LESSONS:"] + ["  • %s (faisla: %s)" % (l["lesson"],
                                                            l["question"][:60])
                                   for l in ls])
        if o == "calibration":
            return json.dumps(calibration(), indent=2, ensure_ascii=False)
        if o == "postmortem":
            r = postmortem(decision_id or q, outcome or text)
            return ("🧠 lesson: %s" % r["lesson"]) if r.get("ok") \
                else "❌ " + r.get("error", "")
        if o == "providers":
            return providers_view()
        if o == "models":
            ms = select_models(q or text or "general", k=6)
            return "\n".join("  • %s — %s" % (m["name"], m["q"][:100])
                             for m in ms) or "(koi model nahi)"
        return ("❓ unknown op '%s' — op: think | decide | plan | review | rank | "
                "brainstorm | journal | lessons | calibration | postmortem | "
                "providers | models | help" % o)
    except Exception as e:  # noqa: BLE001
        return "❌ mind error: %s" % e


_OPS = {"help": "help", "think": "think", "soch": "think", "decide": "decide",
        "plan": "plan", "review": "review", "rank": "rank",
        "prioritize": "rank", "brainstorm": "brainstorm", "journal": "journal",
        "lessons": "lessons", "calibration": "calibration",
        "postmortem": "postmortem", "providers": "providers",
        "models": "models"}


def handle_mind_command(text: str, raw: str = "") -> str:
    """master_brain route: `mind <op> ...` — leader ka dimmag."""
    t = str(raw or text or "").strip()
    low = t.casefold()
    body = t
    for pfx in ("mind ", "mind"):
        if low.startswith(pfx):
            body = t[len(pfx):].strip()
            break
    if not body:
        return check_view()
    first, _sep, rest = body.partition(" ")
    op = _OPS.get(first.casefold())
    arg = rest.strip()
    try:
        if op is None:
            return _render(think(body))
        if op == "help":
            return check_view()
        if op == "journal":
            return tool_mind(op="journal")
        if op == "lessons":
            return tool_mind(op="lessons", question=arg)
        if op == "calibration":
            return tool_mind(op="calibration")
        if op == "providers":
            return tool_mind(op="providers")
        if op == "models":
            return tool_mind(op="models", question=arg)
        if op == "postmortem":
            did, _s, out = arg.partition(" ")
            return tool_mind(op="postmortem", decision_id=did, outcome=out)
        if op in ("think", "decide", "plan", "review", "rank", "brainstorm"):
            mode = "rank" if op == "prioritize" else op
            return _render(think(arg or body, mode=mode))
    except Exception as e:  # noqa: BLE001
        return "❌ mind: %s" % e
    return check_view()


__all__ = [
    "VERSION", "MODELS", "PERSPECTIVES", "select_models", "think", "decide",
    "plan", "review", "rank", "brainstorm",
    "journal_list", "lessons", "calibration", "postmortem", "check_view",
    "providers_view", "tool_mind", "handle_mind_command", "journal_path",
    "audit_path",
]
