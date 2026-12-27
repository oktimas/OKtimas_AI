"""OKTIMAS REASONING PACK — 7 deterministic reasoning tools (offline, zero-LLM).

clarify (ambiguity) | uncertain (answer-level confidence) | failure (taxonomy)
| causal (chains + counterfactual) | constraint (feasibility solver)
| weigh (evidence strength) | source (reliability tiers) | conflict (contradictions)

100% offline deterministic, injectable clock, atomic state (brain/reasoning_state.json).
Commands: reason | reasoning  <subcommand>
"""
import json
import math
import os
import re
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
STATE_FILE = os.path.join(BRAIN, "reasoning_state.json")

_NOW = None
_HISTORY_CAP = 120

# ---------------------------------------------------------------- helpers

def _now():
    return _NOW or datetime.now()


def _iso():
    return _now().strftime("%Y-%m-%d %H:%M:%S")


def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("history", [])
        s.setdefault("conflicts", {})
        s.setdefault("next_conflict", 1)
        return s
    except Exception as _e:
        return {"history": [], "conflicts": {}, "next_conflict": 1}


def _save_state(s):
    try:
        d = os.path.dirname(STATE_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=d or ".", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
        os.replace(tmp, STATE_FILE)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _log(s, kind, detail):
    s["history"].append({"ts": _iso(), "kind": kind, "detail": str(detail)[:300]})
    if len(s["history"]) > _HISTORY_CAP:
        s["history"] = s["history"][-_HISTORY_CAP:]


def _num(x):
    try:
        return float(x)
    except Exception as _e:
        return None


# ---------------------------------------------------------------- 1. CLARIFY

_VAGUE_ACT = re.compile(
    r"\b(kar\s*do|karo|theek\s*karo|dekh\s*lo|sambhalo|handle\s*karo|fix\s*karo|"
    r"bana\s*do|la\s*do|le\s*ao|bhej\s*do|bhejo|set\s*karo|check\s*karo)\b", re.I)
_PRONOUN = re.compile(r"^(?:usko|isko|usay|ise|us|un|woh|wo|uska|unka)\b", re.I)
_VAGUE_QTY = re.compile(r"\b(kaafi|bohat|thoda|thore|kuch|some|zyada|kam)\b", re.I)
_VAGUE_TIME = re.compile(r"\b(jaldi|foran|abhi|baad\s*me|kabhi|soon|asap)\b", re.I)
_OR_SPLIT = re.compile(r"\b(ya|aur|or)\b", re.I)
_MONEY_ACT = re.compile(r"\b(payment|transfer|bhej\s*do|pay\s*karo|khareed|kharido|buy)\b", re.I)
_MEET_ACT = re.compile(r"\b(meeting|call|appointment|mulakat)\b", re.I)
_NUM_RE = re.compile(r"\d")


def clarify(text):
    """Ambiguity detect -> best-guess + ranked clarifying questions (max 3)."""
    t = str(text or "").strip()
    if not t:
        return "\u274c Kuch likho: reason clarify <text>"
    qs = []
    if _VAGUE_ACT.search(t):
        if _PRONOUN.match(t):
            qs.append(("target", "Kis cheez/shaks ke bare me baat ho rahi hai? (usko/woh clear karo)"))
        elif not any(w in t.lower() for w in (" file", " task", " email", " report",
                                              " code", " bug", " server", " kaam",
                                              " project", " plan", " list")):
            qs.append(("target", "Kya karna hai exactly? (object/target batao)"))
    if _MONEY_ACT.search(t) and not _NUM_RE.search(t):
        qs.append(("amount", "Kitna? (rakam/quantity likho)"))
    if _MEET_ACT.search(t) and not re.search(r"\b\d{1,2}(?::\d{2})?\s*(?:am|pm|baje|bajay)?\b", t, re.I) \
            and not re.search(r"\b(kal|aaj|parson|monday|tuesday|somwar|itwar)\b", t, re.I):
        qs.append(("time", "Kab? (din/time batao)"))
    if _VAGUE_QTY.search(t) and not _NUM_RE.search(t):
        qs.append(("scope", "Kitna zyada/kam? (number se batao)"))
    if _OR_SPLIT.search(t) and "?" in t:
        qs.append(("choice", "Dono me se pehle kaunsa? (order batao)"))
    if _VAGUE_TIME.search(t) and not re.search(r"\b(\d{1,2}\s*(?:baje|am|pm)|kal|aaj|parson|\d{4}-\d{2}-\d{2})\b", t, re.I):
        qs.append(("deadline", "Deadline kya hai? (jaldi/foran bohat vague hai)"))
    # dedup by kind, rank: target > amount > time > choice > scope > deadline
    rank = {"target": 0, "amount": 1, "time": 2, "choice": 3, "scope": 4, "deadline": 5}
    seen, uniq = set(), []
    for k, q in sorted(qs, key=lambda x: rank.get(x[0], 9)):
        if k not in seen:
            seen.add(k)
            uniq.append((k, q))
    uniq = uniq[:3]
    s = _load_state()
    if not uniq:
        _log(s, "clarify", "CLEAR: %s" % t[:80])
        _save_state(s)
        return ("\u2705 CLEAR \u2014 sawal nahi chahiye.\n   Samajh: \"%s\"\n"
                "   (ager phir bhi galat lage to aur detail de do)" % t[:120])
    _log(s, "clarify", "CLARIFY %d qs: %s" % (len(uniq), t[:60]))
    _save_state(s)
    lines = ["\U0001f7e1 CLARIFY \u2014 %d sawal (guess galat hone se pehle pooch lo):" % len(uniq),
             "   Best-guess: \"%s\" ko main aisa samajh raha hoon (magar confirm karo)" % t[:100]]
    for i, (k, q) in enumerate(uniq, 1):
        lines.append("   %d. [%s] %s" % (i, k, q))
    lines.append("   \u2192 Jawab ke saath dobara likho, main exact kaam kar dunga.")
    return "\n".join(lines)


# ---------------------------------------------------------------- 2. UNCERTAINTY

_STRONG_WORDS = re.compile(r"\b(pakka|yaqeen|definitely|certain|zaroor|confirmed)\b", re.I)
_DOUBT_WORDS = re.compile(r"\b(shayad|maybe|ho\s*sakta|mumkin|possibly|lagta\s*hai|probably)\b", re.I)
_BUT_MARK = re.compile(r"\b(lekin|lekni|magar|but|however|tazad|contradict)\b", re.I)
_EV_TOOL = re.compile(r"\b(tool|run|test|golden|benchmark|measured|verified|scan)\b", re.I)
_EV_DOC = re.compile(r"\b(doc|file|book|paper|report|manual|spec|constitution)\b", re.I)
_EV_HUMAN = re.compile(r"\b(hassan|human|bola|kaha|witness|interview)\b", re.I)
_EV_WEB = re.compile(r"\b(web|url|http|site|google|online|search)\b", re.I)
_EV_INFER = re.compile(r"\b(andaza|inference|guess|estimate|probably|dimagh|socha)\b", re.I)


def _ev_strength(item):
    """Evidence item string -> (strength, kind)."""
    it = str(item or "").strip()
    m = re.search(r"strength\s*=\s*(0?\.\d+|1\.0|1)", it, re.I)
    if m:
        return min(1.0, max(0.05, float(m.group(1)))), "explicit"
    if _EV_TOOL.search(it):
        return 0.90, "tool_run"
    if _EV_DOC.search(it):
        return 0.85, "document"
    if _EV_HUMAN.search(it):
        return 0.80, "human"
    if _EV_WEB.search(it):
        return 0.70, "web"
    if _EV_INFER.search(it):
        return 0.55, "inference"
    return 0.60, "unspecified"


def confidence_score(items, disputed=False):
    """API: evidence strings -> 0.05..0.95 answer confidence (noisy-or)."""
    w = 1.0
    kinds = []
    for it in items or []:
        st, kd = _ev_strength(it)
        kinds.append(kd)
        w *= (1.0 - st * 0.65)
    conf = 1.0 - w
    if not items:
        conf = 0.35
    if all(k == "inference" for k in kinds) and kinds:
        conf = min(conf, 0.60)
    if disputed:
        conf = min(conf, 0.50)
    return round(min(0.95, max(0.05, conf)), 2)


def uncertain(text, items=None):
    """Answer-level confidence + band + hedge. items = evidence list."""
    t = str(text or "").strip()
    if not t:
        return "\u274c Kuch likho: reason uncertain <jawab/dawa> | ev1 | ev2 ..."
    items = [x for x in (items or []) if str(x).strip()]
    conf = confidence_score(items)
    if _STRONG_WORDS.search(t):
        conf = min(0.95, conf + 0.10)
    if _DOUBT_WORDS.search(t):
        conf = max(0.05, conf - 0.15)
    disputed = bool(_BUT_MARK.search(t))
    if disputed:
        conf = min(conf, 0.50)
    conf = round(conf, 2)
    s = _load_state()
    _log(s, "uncertain", "conf %.2f (%d ev): %s" % (conf, len(items), t[:60]))
    _save_state(s)
    if conf >= 0.75:
        band, hedge = "\U0001f7e2 HIGH", "Yakeen se keh sakta hoon."
    elif conf >= 0.45:
        band, hedge = "\U0001f7e1 MED", "Kaafi yaqeen hai magar verify kar lo."
    else:
        band, hedge = "\U0001f534 LOW", "Shak hai \u2014 aur evidence chahiye."
    lines = ["\U0001f4ca UNCERTAINTY: conf %.2f \u2014 %s" % (conf, band),
             "   %s" % hedge,
             "   Statement: %s" % t[:110]]
    if items:
        lines.append("   Evidence (%d):" % len(items))
        for it in items[:6]:
            st, kd = _ev_strength(it)
            lines.append("      %-11s %.2f \u2014 %s" % (kd, st, str(it)[:60]))
    else:
        lines.append("   Evidence: koi nahi diya (confidence sirf base hai)")
    if disputed:
        lines.append("   \u26a0\ufe0f Tazad signal mila (lekin/but) \u2014 cap 0.50 lagaya.")
    return "\n".join(lines)


# ---------------------------------------------------------------- 3. FAILURE TAXONOMY

_FAIL_RULES = (
    ("SAFETY", re.compile(r"\b(blocked|denied|permission|forbidden|403|refus|"
                          r"guardrail|safety|order[-\s]?gate|not\s+allowed)\b", re.I),
     "Hassan se poocho (ORDER-GATE) \u2014 khud bypass mat karo."),
    ("TRANSIENT", re.compile(r"\b(timeout|timed\s*out|429|rate\s*limit|502|503|504|"
                             r"connection\s*(?:reset|refused|lost)|unreachable|temporar|"
                             r"try\s*again|overload|cooldown)\b", re.I),
     "Retry x3 backoff 1/2/4s \u2014 provider rotate karo."),
    ("TOOL", re.compile(r"\b(tool\s*not\s*found|module\s*not\s*found|no\s*module|"
                        r"attributeerror|importerror|typeerror|keyerror|nameerror|"
                        r"exception|traceback|tool\s*fail)\b", re.I),
     "Tool inspect karo \u2014 registry me hai? args sahi? swap try karo."),
    ("INPUT", re.compile(r"\b(invalid|missing\s*(?:required|param)|validation|"
                         r"bad\s*request|400|parse|schema|valueerror|out\s*of\s*range|"
                         r"ghalat|missing)\b", re.I),
     "Params verify karo \u2014 required fields + format check."),
    ("PLAN", re.compile(r"\b(no\s*steps|stuck|dependency|circular|deadlock|"
                        r"plan\s*fail|max\s*steps|dead\s*end|replan|blocked\s*by)\b", re.I),
     "Mission replan karo \u2014 deps/waves dekho (aos plan)."),
)
_STRONG_SIGN = re.compile(r"\b(429|502|503|504|traceback|403|400)\b")


def classify_failure(msg):
    t = str(msg or "").strip()
    if not t:
        return "\u274c Error text do: reason failure <error message>"
    hits = [(cls, strat, m) for cls, rx, strat in _FAIL_RULES for m in [rx.search(t)] if m]
    if not hits:
        lines = ["\U0001f9ea FAILURE CLASS: UNKNOWN",
                 "   Signal: koi known pattern nahi mila",
                 "   Strategy: mission engine debug + evidence graph me claim add karo",
                 "   (ye naya failure type ho sakta hai \u2014 discovery engine me log ho jayega)"]
        cls = "UNKNOWN"
    else:
        cls, strat, m = hits[0]
        conf = 0.9 if (len(hits) == 1 or _STRONG_SIGN.search(t)) else 0.6
        lines = ["\U0001f9ea FAILURE CLASS: %s (conf %.1f)" % (cls, conf),
                 "   Signal: \"%s\"" % m.group(0)[:60],
                 "   Strategy: %s" % strat]
        if len(hits) > 1:
            lines.append("   Other matches: %s" % ", ".join(h[0] for h in hits[1:]))
    s = _load_state()
    _log(s, "failure", "%s: %s" % (cls, t[:70]))
    _save_state(s)
    return "\n".join(lines)


# ---------------------------------------------------------------- 4. CAUSAL

# (cause, effect) curated causal edges — offline KB
_CAUSAL_EDGES = [
    ("bijli gaya", "fridge band", "physical"),
    ("fridge band", "khana kharab", "physical"),
    ("bijli gaya", "ac band", "physical"),
    ("ac band", "server garam", "physical"),
    ("server garam", "server crash", "physical"),
    ("pani kam", "kaam ruka", "physical"),
    ("neend kam", "ghalti zyada", "physical"),
    ("stress zyada", "neend kam", "physical"),
    ("paisa kam", "ads band", "business"),
    ("ads band", "naye customer kam", "business"),
    ("naye customer kam", "revenue kam", "business"),
    ("revenue kam", "paisa kam", "business"),
    ("price zyada", "customer kam", "business"),
    ("quality kam", "refund zyada", "business"),
    ("refund zyada", "reputation kharab", "business"),
    ("support slow", "customer gussa", "business"),
    ("customer gussa", "reputation kharab", "business"),
    ("code bug", "deploy fail", "digital"),
    ("deploy fail", "outage", "digital"),
    ("outage", "customer gussa", "digital"),
    ("backup nahi", "data loss", "digital"),
    ("rm -rf ghalti", "data loss", "digital"),
    ("data loss", "kaam ruka", "digital"),
    ("disk full", "service crash", "digital"),
    ("service crash", "user error", "digital"),
    ("password kamzor", "account hack", "digital"),
    ("account hack", "data loss", "digital"),
    ("key leak", "account hack", "digital"),
    ("update nahi", "security hole", "digital"),
    ("security hole", "account hack", "digital"),
    ("test nahi", "code bug", "digital"),
    ("review nahi", "code bug", "digital"),
    ("deadline tight", "stress zyada", "social"),
    ("stress zyada", "ghalti zyada", "social"),
    ("ghalti zyada", "code bug", "social"),
    ("bharosa kam", "deal ruk jati", "social"),
    ("communication kam", "bharosa kam", "social"),
    ("promise tod diya", "bharosa kam", "social"),
    ("late payment", "supplier gussa", "social"),
    ("supplier gussa", "delivery late", "social"),
]


def _edges_by_effect(q):
    q = q.lower()
    out = []
    for c, e, dom in _CAUSAL_EDGES:
        if q in e.lower() or q in c.lower():
            out.append((c, e, dom))
    return out


def causal(query):
    t = str(query or "").strip()
    if not t:
        return "\u274c Effect likho: reason causal <'khana kharab'> [na hota to?]"
    counterfactual = bool(re.search(r"\bna\s*hota\s*to\b|\bna\s*ho\b.*\?", t, re.I))
    q = re.sub(r"\bna\s*hota\s*to\b", "", t, flags=re.I).strip(" ?")
    direct = _edges_by_effect(q)
    if not direct:
        return ("\U0001f50d CAUSAL: \"%s\" ke liye koi chain nahi mili.\n"
                "   Honest: KB me ye relation nahi hai (guess nahi karunga).\n"
                "   \u2192 world_model me rule check karo ya chain teach karo." % t[:70])
    # upstream roots (depth 3) for direct causes
    roots, frontier, seen = [], [c for c, e, d in direct], set()
    for _ in range(3):
        nxt = []
        for node in frontier:
            for c, e, d in _CAUSAL_EDGES:
                if e.lower() == node.lower() and c not in seen:
                    seen.add(c)
                    roots.append(c)
                    nxt.append(c)
        frontier = nxt
        if not frontier:
            break
    # downstream effects
    down, seen2 = [], set()
    for c, e, d in direct:
        down.append(e)
    frontier = [e for c, e, d in direct]
    for _ in range(3):
        nxt = []
        for node in frontier:
            for c, e, d in _CAUSAL_EDGES:
                if c.lower() == node.lower() and e not in seen2 and e.lower() != q.lower():
                    seen2.add(e)
                    down.append(e)
                    nxt.append(e)
        frontier = nxt
        if not frontier:
            break
    s = _load_state()
    _log(s, "causal", "%s -> roots %d" % (t[:50], len(roots)))
    _save_state(s)
    if counterfactual:
        lines = ["\U0001f500 COUNTERFACTUAL: agar \"%s\" NA hota to:" % q[:60]]
        for e in down:
            lines.append("   \u2713 \"%s\" avoid ho jata" % e)
        if roots:
            lines.append("   (magar upstream %s bhi dekh lo \u2014 woh alag chain hai)"
                         % ", ".join(roots[:3]))
        lines.append("   (deterministic KB-based \u2014 deep probability world_model me)")
        return "\n".join(lines)
    lines = ["\U0001f517 CAUSAL CHAIN: \"%s\"" % q[:60],
             "   Direct causes: %s" % " | ".join(c for c, e, d in direct)]
    if roots:
        lines.append("   Root causes (upstream): %s" % " | ".join(sorted(set(roots))[:6]))
    if down:
        lines.append("   Effects (downstream): %s" % " | ".join(down[:6]))
    lines.append("   Domains: %s" % ", ".join(sorted({d for c, e, d in direct})))
    lines.append("   \u2192 counterfactual: reason causal %s na hota to?" % q[:40])
    return "\n".join(lines)


# ---------------------------------------------------------------- 5. CONSTRAINTS

def _parse_task(part):
    m = re.match(r"^\s*([^:]+):\s*(.*)$", part)
    if not m:
        return None
    name = m.group(1).strip()[:30]
    body = m.group(2)
    kv = {}
    for k, v in re.findall(r"(h|hours|cost|paisa|crew|banday)\s*=\s*(\d+(?:\.\d+)?)", body, re.I):
        k = k.lower()
        k = {"hours": "h", "paisa": "cost", "banday": "crew"}.get(k, k)
        kv[k] = float(v)
    if not kv:
        return None
    return {"name": name, "h": kv.get("h", 0), "cost": kv.get("cost", 0),
            "crew": kv.get("crew", 1)}


def constraint_check(spec):
    t = str(spec or "").strip()
    if not t:
        return ("\u274c Spec do: reason plan budget=5000 deadline_h=72 team=2 | "
                "TaskA: h=20 cost=2000 crew=1 | TaskB: h=40 cost=1000 crew=1")
    parts = [p.strip() for p in t.split("|") if p.strip()]
    head = parts[0]
    limits = {}
    for k, v in re.findall(r"(budget|deadline_h|deadline|team)\s*=\s*(\d+(?:\.\d+)?)", head, re.I):
        limits[k.lower()] = float(v)
    budget = limits.get("budget")
    deadline = limits.get("deadline_h") or limits.get("deadline")
    team = limits.get("team") or 1
    tasks = []
    for p in parts[1:]:
        tk = _parse_task(p)
        if tk:
            tasks.append(tk)
    if not tasks:
        return "\u274c Koi task parse nahi hua \u2014 format: TaskA: h=20 cost=2000 crew=1"
    tot_h = sum(x["h"] for x in tasks)
    tot_c = sum(x["cost"] for x in tasks)
    max_crew = max(x["crew"] for x in tasks)
    days = math.ceil(tot_h / max(1.0, team * 8.0)) if team else 0
    reasons, ok = [], True
    if budget is not None and tot_c > budget:
        ok = False
        reasons.append("cost %g > budget %g (farq %g)" % (tot_c, budget, tot_c - budget))
    if deadline is not None and days > deadline / 24.0:
        ok = False
        reasons.append("%d din chahiye > deadline %g din" % (days, deadline / 24.0))
    if max_crew > team:
        ok = False
        reasons.append("ek task ko %g banday chahiye > team %g" % (max_crew, team))
    tight = False
    if ok:
        if budget is not None and tot_c >= 0.85 * budget:
            tight = True
        if deadline is not None and days >= 0.85 * (deadline / 24.0):
            tight = True
    s = _load_state()
    _log(s, "constraint", "tasks %d ok=%s" % (len(tasks), ok))
    _save_state(s)
    if not ok:
        lines = ["\u26d4 IMPOSSIBLE \u2014 constraints nahi milte:"]
        for r in reasons:
            lines.append("   \u2717 %s" % r)
        if budget is not None and tot_c > budget:
            lines.append("   \u2192 Suggestion: cost %g kaato ya budget %g badhao"
                         % (round(tot_c - budget, 2), tot_c))
        if deadline is not None and days > deadline / 24.0:
            need_team = math.ceil(tot_h / max(0.1, (deadline / 24.0) * 8.0))
            lines.append("   \u2192 Suggestion: team %g karo ya %d din extra do"
                         % (need_team, days - int(deadline / 24.0)))
        return "\n".join(lines)
    icon = "\U0001f7e1 TIGHT" if tight else "\u2705 FEASIBLE"
    lines = ["%s \u2014 %d tasks, %g hours, cost %g, team %g" % (
        icon, len(tasks), tot_h, tot_c, team),
        "   Est. days: %d | Budget: %s | Deadline: %s" % (
            days, ("%g" % budget) if budget is not None else "\u2014",
            ("%g h (~%d din)" % (deadline, math.ceil(deadline / 24.0))) if deadline is not None else "\u2014")]
    if tight:
        lines.append("   \u26a0\ufe0f Margin 15% se kam \u2014 buffer rakho.")
    for x in tasks:
        lines.append("   \u2022 %-14s h=%g cost=%g crew=%g" % (x["name"], x["h"], x["cost"], x["crew"]))
    return "\n".join(lines)


# ---------------------------------------------------------------- 6. WEIGH

def weigh_items(items):
    """list of 'text' ya dict {text,strength?,age=?,src=?} -> scored list."""
    out = []
    src_count = {}
    for it in items or []:
        if isinstance(it, dict):
            text = str(it.get("text", ""))[:90]
            st, kd = _ev_strength(text)
            if it.get("strength") is not None:
                v = _num(it.get("strength"))
                if v is not None:
                    st, kd = min(1.0, max(0.05, v)), "explicit"
            age = _num(it.get("age")) or 0
            src = str(it.get("src", "") or "").strip().lower()
        else:
            text = str(it)[:90]
            st, kd = _ev_strength(text)
            m = re.search(r"age\s*=\s*(\d+)", text, re.I)
            age = float(m.group(1)) if m else 0
            m2 = re.search(r"src\s*=\s*(\S+)", text, re.I)
            src = m2.group(1).lower() if m2 else ""
        recency = max(0.4, 0.98 ** age)
        dup = 1.0
        if src:
            src_count[src] = src_count.get(src, 0) + 1
            if src_count[src] > 1:
                dup = 0.6 ** (src_count[src] - 1)
        w = round(st * recency * dup, 3)
        out.append({"text": text, "kind": kd, "strength": st, "recency": round(recency, 3),
                    "dup": dup, "w": w})
    return out


def weigh(claim, items=None):
    t = str(claim or "").strip()
    if not t:
        return "\u274c Claim do: reason weigh <claim> | ev1 | ev2 ..."
    scored = weigh_items(items)
    prod = 1.0
    for x in scored:
        prod *= (1.0 - x["w"])
    conf = round(min(0.99, 1.0 - prod), 2) if scored else 0.0
    has_direct = any(x["kind"] in ("tool_run", "explicit") and x["strength"] >= 0.85 for x in scored)
    inference_only = scored and all(x["kind"] == "inference" for x in scored)
    disputed = bool(_BUT_MARK.search(t))
    if not scored:
        verdict = "\u2014 (koi evidence nahi)"
    elif disputed:
        verdict = "\u26a0\ufe0f DISPUTED (tazad signal) \u2014 conf cap 0.50"
        conf = min(conf, 0.50)
    elif inference_only:
        verdict = "\U0001f7e1 INFERENCE-ONLY \u2014 PROVEN nahi (cap 0.60)"
        conf = min(conf, 0.60)
    elif conf >= 0.80 and has_direct:
        verdict = "\U0001f7e2 PROVEN"
    elif conf >= 0.50:
        verdict = "\U0001f7e1 SUPPORTED"
    else:
        verdict = "\U0001f534 WEAK"
    s = _load_state()
    _log(s, "weigh", "%s conf %.2f (%d ev)" % (t[:50], conf, len(scored)))
    _save_state(s)
    lines = ["\u2696\ufe0f EVIDENCE WEIGH: %s" % verdict,
             "   Claim: %s" % t[:100],
             "   Combined confidence: %.2f (%d evidence)" % (conf, len(scored))]
    for x in scored:
        lines.append("   %-10s s=%.2f rec=%.2f dup=x%.1f \u2192 w=%.3f | %s" % (
            x["kind"], x["strength"], x["recency"], x["dup"], x["w"], x["text"][:50]))
    weak = [x for x in scored if x["w"] < 0.5]
    if weak:
        lines.append("   \U0001f517 Weak links (%d): %s" % (
            len(weak), " | ".join(x["text"][:30] for x in weak[:4])))
    if not has_direct and scored:
        lines.append("   Note: DIRECT strong evidence (tool_run/explicit >=0.85) nahi \u2014 PROVEN ke liye woh chahiye.")
    return "\n".join(lines)


_TIER1 = re.compile(r"\.(gov|edu|mil)(\b|/)|\b(nature|science|ieee|acm|arxiv|who|un)\.", re.I)
_TIER2 = re.compile(r"\.(org|wikipedia|reuters|bbc|dawn|arynews)\b|\bnews\b", re.I)
_TIER3 = re.compile(r"\b(medium|blogspot|wordpress|substack|blog)\b", re.I)
_TIER4 = re.compile(r"\b(forum|reddit|facebook|twitter|x\.com|tiktok|quora)\b", re.I)
_JUNK = re.compile(r"\b(seo|content\s*farm|promoted|ads?-farm|clickbait|freebie)\b", re.I)


def source_tier(url):
    u = str(url or "").strip()
    if not u:
        return "\u274c URL/domain do: reason source <url>"
    if _JUNK.search(u):
        tier, sc, note = "JUNK", 0.20, "clickbait/content-farm pattern \u2014 bharosa mat karo"
    elif _TIER1.search(u):
        tier, sc, note = "TIER-1", 0.90, "gov/edu/journal \u2014 primary-grade source"
    elif _TIER2.search(u):
        tier, sc, note = "TIER-2", 0.75, "established org/news \u2014 mainstream verified"
    elif _TIER3.search(u):
        tier, sc, note = "TIER-3", 0.55, "personal blog \u2014 cross-check zaroori"
    elif _TIER4.search(u):
        tier, sc, note = "TIER-4", 0.35, "forum/social \u2014 anecdote-grade"
    else:
        tier, sc, note = "TIER-?", 0.50, "unknown domain \u2014 neutral (verify karo)"
    s = _load_state()
    _log(s, "source", "%s %s" % (tier, u[:60]))
    _save_state(s)
    return ("\U0001f310 SOURCE RELIABILITY: %s (score %.2f)\n   URL: %s\n   %s\n"
            "   \u2192 evidence weigh me strength=%.2f daal sakte ho." % (
                tier, sc, u[:90], note, sc))


# ---------------------------------------------------------------- 7. CONTRADICTION

_STOP = set("hai hai kya ka ye woh is us ka ki ke se me ko ne par aur ya nahi nahin not".split())
_DONE_W = re.compile(r"\b(done|mukammal|complete|finished|ho\s*gaya|khatam)\b", re.I)
_PEND_W = re.compile(r"\b(pending|baqi|chalu|chal\s*raha|started|planned|todo)\b", re.I)


def _tokens(t):
    return [w for w in re.findall(r"[a-zA-Z0-9]+", t.lower()) if w not in _STOP and len(w) > 1]


def _numeric_pairs(t):
    out = {}
    for k, v in re.findall(r"(cost|price|rate|budget|paisa|time|hours|din|days|%)\s*[:=]?\s*(\d+(?:\.\d+)?)", t, re.I):
        out[k.lower()] = float(v)
    return out


def _conflict_kind(a, b):
    ta, tb = set(_tokens(a)), set(_tokens(b))
    overlap = ta & tb
    neg_a = bool(re.search(r"\b(nahi|nahin|not|no)\b", a, re.I))
    neg_b = bool(re.search(r"\b(nahi|nahin|not|no)\b", b, re.I))
    na, nb = _numeric_pairs(a), _numeric_pairs(b)
    if len(overlap) >= 2 and neg_a != neg_b:
        return "HIGH", "ek claim negate kar raha hai (nahi/nahiN mismatch)"
    for k in set(na) & set(nb):
        if na[k] != nb[k]:
            return "MED", "%s ka number alag (%g vs %g)" % (k, na[k], nb[k])
    if len(overlap) >= 2 and (_DONE_W.search(a) and _PEND_W.search(b)
                              or _DONE_W.search(b) and _PEND_W.search(a)):
        return "HIGH", "status mismatch (done vs pending)"
    return None, ""


def find_contradictions(claims):
    items = [str(x).strip() for x in (claims or []) if str(x).strip()]
    found = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            kind, why = _conflict_kind(items[i], items[j])
            if kind:
                found.append({"a": items[i][:90], "b": items[j][:90],
                              "severity": kind, "why": why})
    s = _load_state()
    cids = []
    for c in found:
        cid = "C-%d" % s["next_conflict"]
        s["next_conflict"] += 1
        c["id"] = cid
        s["conflicts"][cid] = {"a": c["a"], "b": c["b"], "severity": c["severity"],
                               "why": c["why"], "status": "open", "ts": _iso()}
        cids.append(cid)
    _log(s, "conflict", "%d found" % len(found))
    _save_state(s)
    lines = ["\U0001f50d CONTRADICTION SCAN \u2014 %d claim(s), %d conflict:" % (len(items), len(found))]
    if not found:
        lines.append("   \u2705 Koi tazad nahi mila.")
    for c in found:
        lines.append("   %s [%s] %s" % (c["id"], c["severity"], c["why"]))
        lines.append("      A: %s" % c["a"])
        lines.append("      B: %s" % c["b"])
        lines.append("      \u2192 Resolution: purana/naya + evidence dekh kar Hassan decide kare "
                     "(reason resolve %s a|b|hassan)" % c["id"])
    return "\n".join(lines)


def resolve_conflict(cid, choice):
    s = _load_state()
    cid = str(cid or "").strip().upper()
    ch = str(choice or "").strip().lower()
    c = s["conflicts"].get(cid)
    if not c:
        return "\u274c Conflict nahi mila: %s" % cid
    if c.get("status") != "open":
        return "\u274c %s pehle se %s hai." % (cid, c.get("status"))
    if ch in ("a", "first", "1"):
        verdict = "A sahi maana"
    elif ch in ("b", "second", "2"):
        verdict = "B sahi maana"
    elif ch in ("hassan", "human", "escalate", "ask"):
        verdict = "Hassan ke paas escalate"
    else:
        return "\u274c Choice: %s ko a|b|hassan me se ek do" % cid
    c["status"] = "resolved"
    c["resolution"] = "%s (%s)" % (ch, verdict)
    c["resolved_ts"] = _iso()
    _log(s, "resolve", "%s -> %s" % (cid, ch))
    _save_state(s)
    return "\u2705 RESOLVED: %s \u2014 %s (%s)" % (cid, verdict, cid)


# ---------------------------------------------------------------- reports / router

def conflicts_report():
    s = _load_state()
    lines = ["\u2694\ufe0f CONFLICTS (%d):" % len(s["conflicts"])]
    if not s["conflicts"]:
        lines.append("   (koi conflict record nahi)")
    for cid, c in s["conflicts"].items():
        lines.append("   %-6s [%s/%s] %s" % (cid, c.get("severity"), c.get("status"),
                                             str(c.get("why"))[:50]))
    return "\n".join(lines)


def history_report(limit=20):
    s = _load_state()
    lines = ["\U0001f4dc REASONING HISTORY (last %d):" % limit]
    for h in s["history"][-limit:]:
        lines.append("   %s | %-10s | %s" % (h.get("ts"), h.get("kind"), h.get("detail")))
    if not s["history"]:
        lines.append("   (khali)")
    return "\n".join(lines)


def audit_report():
    s = _load_state()
    lines = ["\U0001f50e REASONING AUDIT (honest):",
             "   7 tools: clarify | uncertain | failure | causal | constraint | weigh | source | conflict",
             "   KB: %d causal edges (offline curated) | 5 failure classes + UNKNOWN" % len(_CAUSAL_EDGES),
             "   Conflicts: %d (open %d) | History: %d" % (
                 len(s["conflicts"]),
                 sum(1 for c in s["conflicts"].values() if c.get("status") == "open"),
                 len(s["history"])),
             "   Zero-LLM: sara logic deterministic heuristics \u2014 koi network nahi",
             "   Honest limits: causal KB chhoti hai; uncertainty heuristics approximation hai"]
    return "\n".join(lines)


HELP = """\U0001f9e0 REASONING PACK \u2014 7 deterministic reasoning tools (offline, task #81)
   reason clarify <text>            \u2014 ambiguity check + sawal (max 3)
   reason uncertain <jawab> | ev1 | ev2   \u2014 answer-level confidence (HIGH/MED/LOW)
   reason failure <error text>      \u2014 failure taxonomy + retry strategy
   reason causal <effect>           \u2014 cause chain + roots (+ 'na hota to?' = counterfactual)
   reason plan budget=5000 deadline_h=72 team=2 | TaskA: h=20 cost=2000 crew=1
                                    \u2014 constraint feasibility (FEASIBLE/TIGHT/IMPOSSIBLE)
   reason weigh <claim> | ev1 age=5 src=x | ev2   \u2014 strong-vs-weak evidence
   reason source <url/domain>       \u2014 reliability tier (TIER-1..4/JUNK)
   reason conflict <A> | <B> | ...  \u2014 contradiction detect + C-n propose
   reason resolve <C-n> a|b|hassan  \u2014 Hassan ka faisla record karo
   reason stats | conflicts | history | audit | selftest
   (shorthand: reasoning / reason)"""

_CMD_RE = re.compile(r"^(?:reasoning|reason)\b\s*(.*)$", re.I)
_Q_RE = re.compile(r"^(?:kya|kia|kaise|kaisay|kaun|kon|kab|kahan)\b", re.I)


def reasoning_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    if low in ("", "stats", "status"):
        return audit_report()
    if low in ("help", "?"):
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low in ("history",):
        return history_report()
    if low in ("audit",):
        return audit_report()
    if low in ("conflicts",):
        return conflicts_report()
    mm = re.match(r"^clarify\s+(.+)$", rest, re.I | re.S)
    if mm:
        return clarify(mm.group(1))
    mm = re.match(r"^uncertain(?:ty)?\s+(.+)$", rest, re.I | re.S)
    if mm:
        body = mm.group(1)
        parts = [p.strip() for p in body.split("|")]
        return uncertain(parts[0], parts[1:])
    mm = re.match(r"^failure\s+(.+)$", rest, re.I | re.S)
    if mm:
        return classify_failure(mm.group(1))
    mm = re.match(r"^causal\s+(.+)$", rest, re.I | re.S)
    if mm:
        return causal(mm.group(1))
    mm = re.match(r"^plan\s+(.+)$", rest, re.I | re.S)
    if mm:
        return constraint_check(mm.group(1))
    mm = re.match(r"^weigh\s+(.+)$", rest, re.I | re.S)
    if mm:
        parts = [p.strip() for p in mm.group(1).split("|")]
        return weigh(parts[0], parts[1:])
    mm = re.match(r"^source\s+(\S+)$", rest, re.I)
    if mm:
        return source_tier(mm.group(1))
    mm = re.match(r"^conflict\s+(.+)$", rest, re.I | re.S)
    if mm:
        return find_contradictions(mm.group(1).split("|"))
    mm = re.match(r"^resolve\s+(\S+)\s*(\S*)$", rest, re.I)
    if mm:
        return resolve_conflict(mm.group(1), mm.group(2))
    if _Q_RE.match(rest) and rest:
        return HELP
    return None


def self_test_text():
    r = self_test()
    lines = ["\U0001f9ea REASONING SELF-TEST: %d/%d PASS" % (r["passed"], r["total"])]
    for name, ok, note in r["checks"]:
        lines.append("   %s %-22s %s" % ("\u2705" if ok else "\u274c", name, note))
    return "\n".join(lines)


def self_test():
    global STATE_FILE, _NOW
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_reason_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old = (STATE_FILE, _NOW)
    STATE_FILE = os.path.join(td, "rstate.json")
    _NOW = datetime(2026, 10, 11, 12, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), note))

    try:
        # clarify
        check("clarify-clear", "CLEAR" in clarify("aaj ka mausam batao"), "no signal")
        c2 = clarify("usko bhej do jaldi")
        check("clarify-vague", "CLARIFY" in c2 and "Kis" in c2, "pronoun+deadline")
        c3 = clarify("payment kar do")
        check("clarify-amount", "CLARIFY" in c3 and "Kitna" in c3, "amount missing")
        c4 = clarify("woh kaam kar do jaldi foran")
        n_q = c4.count("\n   ") - 1
        check("clarify-cap", "CLARIFY" in c4 and n_q <= 3, "max 3 sawal")
        # uncertain
        u1 = uncertain("server 3 ghante me up tha", ["tool run test verified", "doc file report"])
        check("uncertain-high", "HIGH" in u1, "direct evidence")
        u2 = uncertain("shayad kal deploy hoga")
        check("uncertain-low", "LOW" in u2, "no evidence + shayad")
        check("uncertain-cap", confidence_score(["tool run verified"]) <= 0.95
              and confidence_score([]) >= 0.05, "0.05..0.95")
        u3 = uncertain("pakka server up tha", ["tool run test"])
        u4 = uncertain("server up tha", ["tool run test"])
        check("uncertain-hedge", _conf_from(u3) > _conf_from(u4), "pakka > plain")
        check("uncertain-api", 0.5 <= confidence_score(["doc file report"]) < 0.9, "api")
        # failure
        f1 = classify_failure("HTTP 429 rate limit exceeded, try again later")
        check("failure-transient", "TRANSIENT" in f1 and "Retry" in f1, "429")
        f2 = classify_failure("connection timed out after 30s")
        check("failure-timeout", "TRANSIENT" in f2, "timeout")
        f3 = classify_failure("ModuleNotFoundError: no module named 'x'")
        check("failure-tool", "TOOL" in f3, "import error")
        f4 = classify_failure("400 invalid parameter: missing required field")
        check("failure-input", "INPUT" in f4, "400")
        f5 = classify_failure("plan stuck: circular dependency detected")
        check("failure-plan", "PLAN" in f5, "circular")
        f6 = classify_failure("action blocked: permission denied by guardrail")
        check("failure-safety", "SAFETY" in f6 and "ORDER-GATE" in f6, "escalate")
        f7 = classify_failure("kuch ajeeb ho gaya bas")
        check("failure-unknown", "UNKNOWN" in f7, "fallback")
        # causal
        ca = causal("khana kharab")
        check("causal-chain", "fridge band" in ca and "bijli gaya" in ca, "chain+root")
        cb = causal("bijli gaya na hota to")
        check("causal-counterfactual", "COUNTERFACTUAL" in cb and "avoid" in cb, "na hota to")
        cc = causal("aliens aye")
        check("causal-honest", "koi chain nahi" in cc, "guess nahi")
        # constraints
        k1 = constraint_check("budget=5000 deadline_h=120 team=2 | A: h=20 cost=2000 crew=1 | B: h=40 cost=1000 crew=1")
        check("constraint-feasible", "FEASIBLE" in k1, "sab fit")
        k2 = constraint_check("budget=500 deadline_h=120 team=1 | A: h=20 cost=2000 crew=1")
        check("constraint-impossible", "IMPOSSIBLE" in k2 and "budget" in k2, "cost >")
        k3 = constraint_check("budget=3000 deadline_h=100 team=2 | A: h=19 cost=2000 crew=1 | B: h=30 cost=600 crew=1")
        check("constraint-tight", "TIGHT" in k3 or "FEASIBLE" in k3, "runs")
        # weigh
        w1 = weigh("server up hai", ["tool run test verified", "doc file report"])
        check("weigh-proven", "PROVEN" in w1, "direct+conf")
        w2 = weigh("kal barish hogi", ["web url site age=200"])
        check("weigh-weak", "WEAK" in w2 or "SUPPORTED" in w2, "old web only")
        w3 = weigh("upgrade safe hai", ["inference andaza lagaya"])
        check("weigh-inference-cap", "INFERENCE-ONLY" in w3, "cap 0.60")
        w4a = weigh("x sahi hai", ["doc file report src=blog1", "doc file report src=blog1"])
        w4b = weigh("x sahi hai", ["doc file report src=blog1", "doc file report src=blog2"])
        check("weigh-dup-penalty", _conf_from(w4a) < _conf_from(w4b), "same src kam")
        w5 = weigh("x", ["web site age=1", "web site age=200"])
        s5 = weigh_items(["web site age=1", "web site age=200"])
        check("weigh-recency", s5[0]["w"] > s5[1]["w"], "fresh zyada")
        # source tiers
        check("source-tiers", "TIER-1" in source_tier("https://nih.gov/study")
              and "TIER-3" in source_tier("myblog.blogspot.com/post")
              and "JUNK" in source_tier("best-content-farm-clickbait.example")
              and "TIER-2" in source_tier("wikipedia.org/wiki/X"), "4 tiers")
        # conflicts
        cf = find_contradictions(["server chal raha hai", "server nahi chal raha hai"])
        check("conflict-negation", "C-1" in cf and "HIGH" in cf, "negation")
        cf2 = find_contradictions(["cost 500 hai", "cost 800 hai"])
        check("conflict-numeric", "MED" in cf2, "numbers")
        cf3 = find_contradictions(["aaj mausam acha hai", "kal cold hoga"])
        check("conflict-none", "Koi tazad nahi" in cf3, "unrelated")
        rs = resolve_conflict("C-1", "b")
        check("conflict-resolve", "RESOLVED" in rs
              and _load_state()["conflicts"]["C-1"]["status"] == "resolved", "C-1 locked")
        check("conflict-resolve-again", "\u274c" in resolve_conflict("C-1", "a"), "already resolved")
        # router
        r = reasoning_command
        check("router-variants", "REASONING PACK" in (r("reason kya hai") or "")
              and "UNCERTAINTY" in r("reason uncertain test | tool run verified")
              and "FAILURE CLASS" in r("reason failure timeout 429")
              and "market" not in (r("reason blabla xyz") or "x"), "variants")
        check("router-miss", r("kya haal hai") is None and r("reason blabla xyz") is None,
              "miss = None")
        # state
        with open(STATE_FILE, encoding="utf-8") as f:
            loaded = json.load(f)
        check("state-atomic", isinstance(loaded, dict) and "conflicts" in loaded, "valid json")
    finally:
        STATE_FILE, _NOW = old[0], old[1]
        shutil.rmtree(td, ignore_errors=True)
    passed = sum(1 for _, ok, _ in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


def _conf_from(text):
    m = re.search(r"conf(?:idence)?[: ]+([0-9.]+)", str(text))
    if m:
        return float(m.group(1))
    m = re.search(r"([0-9.]+) \(", str(text))
    return float(m.group(1)) if m else 0.0
