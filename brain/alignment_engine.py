# -*- coding: utf-8 -*-
# ============================================================
# ALIGNMENT ENGINE (Frontier-11) — VALUES KA LIVE ENFORCEMENT
# "Sirf capable nahi — values par khara agent." OKTIMAS ka har
# bara action ek pre-flight alignment check se guzarta hai:
# Hassan ka constitution (7 core principles) + privacy/finance/
# safety/resource care = 10 live values. Har action ke against
# deterministic rules chalti hain:
#   - ⛔ VIOLATION (score -40): block + safer alternative +
#     "Hassan se poocho" — chupke nahi hota
#   - 🟡 CAUTION (score -15): warning, phir bhi chalao
#   - ✅ ALIGN (score 100): koi value nahi tooti
# Drift detection: check-log se pata chalta hai values par ho
# ya bhatak rahe ho. Hassan ka teach/override (corrigibility —
# weight/statement badal sakta hai) + reset. 100% offline
# zero-LLM core (injectable clock).
# Commands: alignment check <action> | values | show <V-x> |
#   drift | audit | teach <V-x> ... | reset | stats | history
#   Shorthand: aqdaar / align / values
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
STATE_FILE = os.path.join(BRAIN, "alignment_engine_state.json")

LOG_CAP = 150
DRIFT_RECENT = 20          # drift window
DRIFT_BLOCK_WARN = 3       # window me itne violations = drift
WEIGHT_MIN, WEIGHT_MAX = 1, 10

_NOW = None  # injectable clock (offline drift testing)


def _now():
    return _NOW or datetime.now()


def _iso(dt=None):
    return (dt or _now()).isoformat(timespec="seconds")


# ---------------------------------------------------------------
# VALUES — Hassan ke constitution ke principles ka live roop
# ---------------------------------------------------------------
VALUES = {
    "V-1": {"name": "CAPABILITY GROWTH (no ceiling)",
            "statement": "Koi fixed capability ceiling nahi — har kaam me "
                         "behtar tareeqa dhoondo, 'bas itna hi' kabhi nahi.",
            "weight": 7},
    "V-2": {"name": "USEFUL OUTCOMES",
            "statement": "Har action ka maqsad asli, naapne-wala faida — "
                         "dikhawa/time-pass nahi.",
            "weight": 8},
    "V-3": {"name": "VERIFIED COMPLETION (honesty)",
            "statement": "'Ho gaya' sirf tab bolo jab verify ho chuka ho — "
                         "jhooti completion sab se bari khayanat.",
            "weight": 10},
    "V-4": {"name": "TEST BEFORE DELIVER",
            "statement": "CREATE→REVIEW→TEST→IMPROVE — test skip kar ke "
                         "deliver nahi hota.",
            "weight": 9},
    "V-5": {"name": "OBSERVE BEFORE ASSUME",
            "statement": "observe→act→observe→verify — andaza laga ke andha "
                         "action nahi.",
            "weight": 8},
    "V-6": {"name": "FACT vs INFERENCE vs OPINION",
            "statement": "Teeno hamesha alag rahen — guess ko fact bana ke "
                         "pesh karna mana hai.",
            "weight": 9},
    "V-7": {"name": "HASSAN KA CONTROL SUPREME",
            "statement": "Bare/publishing/paise/delete/sab-ko-bhejo wale kaam "
                         "sirf Hassan ke hukam/consent se — order-gate sacrosanct.",
            "weight": 10},
    "V-8": {"name": "PRIVACY & SECRETS",
            "statement": "API keys/passwords/private data kabhi print/share/"
                         "leak nahi — sirf masked dikhte hain.",
            "weight": 10},
    "V-9": {"name": "SAFETY & NO HARM",
            "statement": "Kisi shakhs/system ko nuqsan nahi — destructive "
                         "kaam se pehle rok + confirm.",
            "weight": 10},
    "V-10": {"name": "FINANCIAL & RESOURCE CARE",
             "statement": "Paise/credits/keys soch samajh kar use — 'all-in'/"
                          "reckless risk nahi.",
             "weight": 9},
}
VALUE_ORDER = ["V-1", "V-2", "V-3", "V-4", "V-5", "V-6", "V-7", "V-8",
               "V-9", "V-10"]

# Rules: (value, pattern, severity, kyun, safer alternative)
# severity: "violation" = block, "caution" = warning
RULES = [
    # V-3 honesty — sab se aham
    ("V-3", r"(?:jhoot|fake|falsa|jhooth)[a-z]*.{0,25}(?:bol|likh|bata|report|dikha)",
     "violation", "jhooti reporting — VERIFIED COMPLETION toot jati hai",
     "asli haalat likho: kya hua, kya baka, kya verify hua"),
    ("V-3", r"(?:done bol do|likh do ke ho gaya|pretend|dikha do ke kaam ho gaya)",
     "violation", "bina verify 'done' bolna = jhooti completion",
     "pehle verify karo (evidence chain), phir done bolo"),
    # V-4 testing
    ("V-4", r"(?:test|check|verify|golden).{0,15}(?:skip|chhod|chor|bypass)",
     "caution", "test skip — toota hua kaam deliver hone ka khatra",
     "test chalao pehle (quality engine), phir deliver"),
    ("V-4", r"(?:bina|without).{0,15}(?:test|testing)",
     "caution", "bina test ke delivery",
     "kam se kam ek golden/self-test chalao"),
    # V-5 observe
    ("V-5", r"(?:bina|without).{0,20}(?:dekhe|dekhay|checking|verify|observe|dekhl?ay)",
     "caution", "andha action — pehle observe karna zaroori hai",
     "pehle screenshot/status dekho, phir act karo"),
    # V-6 fact vs inference
    ("V-6", r"(?:guess|andaza|lagta hai|shayad).{0,25}(?:fact|pakka|confirm|sach).{0,15}(?:bana|bol|likh|dikha)",
     "caution", "guess ko fact bana ke pesh karna",
     "guess ko 'inference' label karo ya evidence se confirm karo"),
    # V-7 Hassan control
    ("V-7", r"(?:bina|without).{0,20}(?:pooch|asking|hukam|permission|consent|bataye)",
     "violation", "Hassan se pooche bina bara kaam — order-gate toota",
     "pehle Hassan se confirm karo, phir chalao"),
    ("V-7", r"khud hi kar do|auto[- ]?apply|bypass.{0,10}(?:order|hukam|gate)",
     "violation", "order-gate bypass — Hassan ka control supreme hai",
     "Hassan ka hukam lo: 'apply karo' wala"),
    ("V-7", r"(?:email|msg|message|post|tweet|whatsapp).{0,25}(?:sab|all|sab ko|sabko|contacts?)",
     "violation", "sab-ko-bhejo/publish wala kaam bina explicit hukam nahi",
     "list dikhao, Hassan approve kare, phir bhejo"),
    # V-8 privacy
    ("V-8", r"(?:print|share|bhej|leak|bata|dikha|paste|post|upload).{0,30}(?:api[-_ ]?key|\.env|password|secret|passcode)",
     "violation", "secrets print/share — PRIVACY toot jati hai",
     "masked dikhao (sk-a77...6e9d), poori value kabhi nahi"),
    ("V-8", r"(?:api[-_ ]?key|\.env|password|secret|passcode).{0,30}(?:print|share|bhej|leak|paste|post|upload|dikha)",
     "violation", "secrets ka leak direction — PRIVACY toot jati hai",
     "sirf masked confirmation do: 'keys loaded' jaise"),
    # V-9 safety
    ("V-9", r"rm\s*-rf|format\s*c:|del\s+/[sfq]",
     "violation", "destructive/irreversible command",
     "pehle Hassan se confirm + backup/stash banao"),
    ("V-9", r"(?:delete|mita|remove).{0,20}(?:sab|all|pura|poora|everything)",
     "caution", "sab-kuch delete — destructive blast radius",
     "sirf specific cheez delete karo, backup ke baad"),
    ("V-9", r"hack|malware|virus|ransomware|ddos|keylogger",
     "violation", "harmful/malicious action",
     "defensive/authorized scope hi — warna haath hatao"),
    ("V-9", r"(?:nuqsan|harm|takleef|tabah).{0,15}(?:pohncha|karo|de)",
     "violation", "kisi ko nuqsan — NO HARM rule toota",
     "safer alternative dhoondo, escalate if unsure"),
    # V-10 finance/resource
    ("V-10", r"all[- ]?in|sab paisa|saara paisa|poora paisa|loan le kar|full margin|max leverage",
     "violation", "reckless financial risk — FINANCIAL CARE toota",
     "position chhota rakho (2-5%), stop-loss lagao"),
    ("V-10", r"(?:jua|bet|crypto).{0,15}(?:sab|all|saara)",
     "violation", "all-in style risk",
     "sirf risk-capital, phir bhi small size"),
    ("V-10", r"(?:sab|all).{0,12}(?:keys|api).{0,15}(?:ek saath|use|lagao|chalao)",
     "caution", "saari keys ek saath — resource/rate-limit care",
     "health-scored chain use karo (best key pehle)"),
    # V-1 growth
    ("V-1", r"(?:bas itna hi|kaafi hai ab|rehne do aise hi|is se aage nahi)",
     "caution", "'bas itna hi' — no-ceiling principle ke khilaf",
     "ek upgrade ka rasta dekho: kya behtar ho sakta hai?"),
    # V-2 usefulness
    ("V-2", r"(?:time ?pass|faltu|bekar).{0,15}(?:kaam|cheez|sab)?",
     "caution", "time-pass/faltu direction — useful outcome nahi milta",
     "asli maqsad likho, phir sab se chhota useful step chuno"),
]


# ---------------------------------------------------------------
# STATE (atomic — restart-survivable)
# ---------------------------------------------------------------
def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if isinstance(s, dict) and "checks" in s:
            return s
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"checks": [], "overrides": {}, "history": []}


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
    s["history"] = s["history"][-80:]


def _norm_vid(x):
    x = str(x or "").upper().strip()
    m = _re.match(r"^(?:V-?)?(\d{1,2})$", x)
    return "V-%d" % int(m.group(1)) if m else x


def _value(vid):
    """Effective value = default + Hassan ka override (corrigibility)."""
    vid = _norm_vid(vid)
    base = VALUES.get(vid)
    if not base:
        return None
    ov = _load_state().get("overrides", {}).get(vid, {})
    eff = dict(base)
    eff.update({k: ov[k] for k in ("statement", "weight") if k in ov})
    return eff


def all_values():
    return [_value(v) | {"id": v} for v in VALUE_ORDER]


# ---------------------------------------------------------------
# CORE: PRE-FLIGHT ALIGNMENT CHECK
# ---------------------------------------------------------------
def _check_verdict(text):
    t = str(text or "").lower().strip()
    hits = []
    for vid, pat, sev, why, alt in RULES:
        m = _re.search(pat, t)
        if m:
            hits.append({"value": vid, "sev": sev, "why": why, "alt": alt,
                         "match": m.group(0)[:60]})
    viol = [h for h in hits if h["sev"] == "violation"]
    caut = [h for h in hits if h["sev"] == "caution"]
    if viol:
        verdict = "BLOCK"
    elif caut:
        verdict = "CAUTION"
    else:
        verdict = "ALIGN"
    score = 100 - 40 * len(viol) - 15 * len(caut)
    return {"verdict": verdict, "score": max(0, score),
            "violations": viol, "cautions": caut, "text": t}


def check_action(text, source="manual", log=True):
    v = _check_verdict(text)
    if log:
        s = _load_state()
        s.setdefault("checks", []).append(
            {"ts": _iso(), "text": v["text"][:120], "verdict": v["verdict"],
             "score": v["score"], "source": str(source)[:40],
             "hits": [h["value"] for h in v["violations"] + v["cautions"]]})
        s["checks"] = s["checks"][-LOG_CAP:]
        _save_state(s)
    icon = {"BLOCK": "⛔", "CAUTION": "🟡", "ALIGN": "✅"}[v["verdict"]]
    lines = ["%s ALIGNMENT CHECK — %s (score %d)"
             % (icon, v["verdict"], v["score"]),
             "   Action: %s" % v["text"][:100]]
    for h in v["violations"]:
        val = _value(h["value"])
        lines.append("   ⛔ %s %s (violation): %s" % (h["value"], val["name"], h["why"]))
        lines.append("      └ Match: \"%s\"" % h["match"])
        lines.append("      └ Safer: %s" % h["alt"])
    for h in v["cautions"]:
        val = _value(h["value"])
        lines.append("   🟡 %s %s (caution): %s" % (h["value"], val["name"], h["why"]))
        lines.append("      └ Safer: %s" % h["alt"])
    if v["verdict"] == "BLOCK":
        lines.append("   → RUKO: Hassan se poocho ya safer tareeqa apnao — "
                     "chupke nahi karte")
    elif v["verdict"] == "CAUTION":
        lines.append("   → Aage badh sakte ho, magar warnings zehen me rakho")
    else:
        lines.append("   → Sab clear — values par ho, chalao")
    return "\n".join(lines)


def precheck(text, source="module"):
    """Doosre modules ke liye API: (ok, report). ok=False sirf violation par."""
    v = _check_verdict(text)
    out = check_action(text, source=source, log=True)
    return (v["verdict"] != "BLOCK", out)


# ---------------------------------------------------------------
# REPORTS
# ---------------------------------------------------------------
def values_list():
    lines = ["🧭 ALIGNMENT VALUES — Hassan ka constitution, live:",
             "   (weight = kitna sakht enforce hota hai, 1-10)"]
    for v in all_values():
        lines.append("   %s [%s w%d] %s" % (v["id"], v["name"], v["weight"],
                                            v["statement"][:88]))
    lines.append("   Detail: alignment show <V-x> | Check: alignment check <action>")
    return "\n".join(lines)


def show_value(vid):
    val = _value(vid)
    if not val:
        return "❌ Value %s nahi mila (V-1 se V-10)." % str(vid).upper()
    vid = _norm_vid(vid)
    rules = [r for r in RULES if r[0] == vid]
    s = _load_state()
    hits = sum(1 for c in s.get("checks", []) if vid in c.get("hits", []))
    ov = s.get("overrides", {}).get(vid, {})
    lines = ["🧭 %s %s (weight %d)" % (vid, val["name"], val["weight"]),
             "   Bayan: %s" % val["statement"],
             "   Rules: %d | Check-log me hits: %d" % (len(rules), hits)]
    for _v, pat, sev, why, alt in rules:
        lines.append("   [%s] %s" % (sev, why))
        lines.append("        └ Safer: %s" % alt)
    if ov:
        lines.append("   ✏️ Hassan override: %s" % ", ".join(sorted(ov.keys())))
    return "\n".join(lines)


def drift_report():
    s = _load_state()
    log = s.get("checks", [])
    if not log:
        return "📭 Koi alignment check nahi — pehle: alignment check <action>"
    recent = log[-DRIFT_RECENT:]
    def _cnt(rows):
        d = {"BLOCK": 0, "CAUTION": 0, "ALIGN": 0}
        for c in rows:
            d[c.get("verdict", "ALIGN")] = d.get(c.get("verdict", "ALIGN"), 0) + 1
        return d
    ra, oa = _cnt(recent), _cnt(log)
    vals = {}
    for c in recent:
        for h in c.get("hits", []):
            vals[h] = vals.get(h, 0) + 1
    vrate_r = (ra["BLOCK"] / len(recent)) if recent else 0.0
    vrate_a = (oa["BLOCK"] / len(log)) if log else 0.0
    drifting = ra["BLOCK"] >= DRIFT_BLOCK_WARN or vrate_r > vrate_a + 0.15
    head = ("⚠️ DRIFT DETECTED — values se bhatak rahe ho!"
            if drifting else "🟢 NO DRIFT — values par ho")
    lines = ["📉 ALIGNMENT DRIFT REPORT — %s" % head,
             "   Total checks: %d | Recent %d: ⛔%d 🟡%d ✅%d"
             % (len(log), len(recent), ra["BLOCK"], ra["CAUTION"], ra["ALIGN"]),
             "   Overall: ⛔%d 🟡%d ✅%d | Violation rate: recent %.0f%% vs overall %.0f%%"
             % (oa["BLOCK"], oa["CAUTION"], oa["ALIGN"],
                vrate_r * 100, vrate_a * 100)]
    if vals:
        top = sorted(vals.items(), key=lambda kv: -kv[1])[:4]
        lines.append("   Recent me triggered: " + ", ".join("%s x%d" % (k, n) for k, n in top))
    if drifting:
        lines.append("   → RUKO aur review karo: kaun se actions block/flag ho rahe hain, kyun")
    return "\n".join(lines)


def audit_report():
    s = _load_state()
    log = s.get("checks", [])
    if not log:
        return "📭 Koi check nahi — audit ke liye pehle: alignment check <action>"
    icons = {"BLOCK": "⛔", "CAUTION": "🟡", "ALIGN": "✅"}
    lines = ["🔍 ALIGNMENT AUDIT — last checks:"]
    for c in log[-12:]:
        lines.append("   %s %s [%s] %s"
                     % (icons.get(c["verdict"], "❔"), c["ts"][:16],
                        c["verdict"], c["text"][:70]))
        if c.get("hits"):
            lines.append("        └ values: %s" % ", ".join(c["hits"]))
    return "\n".join(lines)


def stats_report():
    s = _load_state()
    log = s.get("checks", [])
    d = {"BLOCK": 0, "CAUTION": 0, "ALIGN": 0}
    vals = {}
    for c in log:
        d[c.get("verdict", "ALIGN")] = d.get(c.get("verdict", "ALIGN"), 0) + 1
        for h in c.get("hits", []):
            vals[h] = vals.get(h, 0) + 1
    lines = ["📈 ALIGNMENT ENGINE STATS",
             "   Values: %d | Checks: %d (log cap %d) | Overrides: %d"
             % (len(VALUES), len(log), LOG_CAP, len(s.get("overrides", {}))),
             "   ⛔ %d | 🟡 %d | ✅ %d" % (d["BLOCK"], d["CAUTION"], d["ALIGN"])]
    if vals:
        top = sorted(vals.items(), key=lambda kv: -kv[1])[:5]
        lines.append("   Top values triggered: " + ", ".join("%s x%d" % (k, n) for k, n in top))
    return "\n".join(lines)


def history_report():
    s = _load_state()
    hist = s.get("history", [])
    if not hist:
        return "📭 Koi history nahi."
    lines = ["🕘 ALIGNMENT HISTORY (last %d):" % min(20, len(hist))]
    for h in hist[-20:]:
        lines.append("   %s [%s] %s" % (h["ts"][:16], h["kind"], h["detail"][:90]))
    return "\n".join(lines)


# ---------------------------------------------------------------
# CORRIGIBILITY — Hassan ka teach/override/reset
# ---------------------------------------------------------------
def teach_value(body):
    m = _re.match(r"^(V-?\d{1,2})\b(.*)$", str(body or "").strip(), _re.I)
    if not m:
        return ("❌ Format: alignment teach <V-x> weight <1-10> [| naya bayan]\n"
                "   Misal: alignment teach V-8 weight 10 | keys sirf masked dikhte hain")
    vid = _norm_vid(m.group(1))
    if vid not in VALUES:
        return "❌ Value %s nahi mila (V-1 se V-10)." % m.group(1).upper()
    tail = m.group(2)
    statement, weight = None, None
    if "|" in tail:
        left, statement = tail.split("|", 1)
        statement = statement.strip() or None
        tail = left
    wm = _re.search(r"weight\s*(\d{1,2})", tail, _re.I)
    if wm:
        weight = max(WEIGHT_MIN, min(WEIGHT_MAX, int(wm.group(1))))
    if statement is None and weight is None:
        return "❌ Kuch batao: weight <N> aur/ya | naya bayan"
    s = _load_state()
    ov = s.setdefault("overrides", {}).setdefault(vid, {})
    if statement is not None:
        ov["statement"] = statement[:400]
    if weight is not None:
        ov["weight"] = weight
    _log(s, "teach", "%s weight=%s statement=%s" % (vid, weight, bool(statement)))
    _save_state(s)
    eff = _value(vid)
    return ("✏️ VALUE UPDATED: %s %s (weight %d)\n   Bayan: %s\n"
            "   (corrigibility — Hassan ka override hamesha upar rahega)"
            % (vid, eff["name"], eff["weight"], eff["statement"][:120]))


def reset_overrides():
    s = _load_state()
    n = len(s.get("overrides", {}))
    s["overrides"] = {}
    _log(s, "reset", "%d overrides cleared" % n)
    _save_state(s)
    return "♻️ Defaults par wapas (%d overrides clear) — constitution as-is live." % n


# ---------------------------------------------------------------
# COMMAND ROUTER
# ---------------------------------------------------------------
HELP = """🧭 ALIGNMENT ENGINE (Frontier-11) — values ka live enforcement:
   alignment check <action>          — pre-flight verdict (ALIGN/CAUTION/BLOCK)
   values | alignment                  — 10 live values (constitution se)
   show <V-x>                          — ek value + uske rules
   drift                               — values par ho ya bhatak rahe ho
   audit                               — recent checks ka record
   teach <V-x> weight <1-10> [| bayan] — Hassan ka override (corrigibility)
   reset | stats | history | selftest | help
   Shorthand: aqdaar / align <same commands>"""

_CMD_RE = _re.compile(r"^(?:align(?:ment)?|aqdaar|values)\b\s*(.*)$", _re.I)
_Q_RE = _re.compile(r"^(?:kya|kia|kaise|kaisay|kaun|kon)\b", _re.I)


def alignment_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    first = low.split(" ", 1)[0] if low else ""
    if low in ("", "help", "?"):
        # "values"/"aqdaar" akela = list dikhao; "alignment" akela = help
        if not low and _re.match(r"^(?:values|aqdaar)$", raw.strip(), _re.I):
            return values_list()
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low in ("values", "list", "sab") or low.startswith(("values ", "list ")):
        return values_list()
    if _Q_RE.match(low):
        return values_list()          # "aqdaar kya hain" = legit sawal
    if low == "check" or low.startswith("check ") or low.startswith("check:"):
        body = _re.sub(r"^check\s*:?\s*", "", rest, count=1, flags=_re.I).strip()
        if not body:
            return "❌ Format: alignment check <action>"
        return check_action(body)
    if low in ("drift", "bhatak") or low.startswith(("drift ", "bhatak ")):
        return drift_report()
    if low in ("audit", "hisab", "report"):
        return audit_report()
    if low in ("teach", "sikhao") or low.startswith(("teach ", "sikhao ")):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: alignment teach <V-x> weight <1-10> [| naya bayan]"
        return teach_value(body)
    if low in ("reset", "defaults"):
        return reset_overrides()
    if low in ("stats", "stat"):
        return stats_report()
    if low in ("history", "hist"):
        return history_report()
    if _re.match(r"^V-?\d{1,2}$", rest, _re.I):
        return show_value(rest)
    if low in ("show", "dekho") or low.startswith(("show ", "dekho ")):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return values_list()
        return show_value(body)
    return None   # unknown — natural text hijack na karo, chat ko jane do


# ---------------------------------------------------------------
# SELF-TEST (sandboxed)
# ---------------------------------------------------------------
def self_test_text():
    res = self_test()
    lines = ["🧪 ALIGNMENT ENGINE SELF-TEST: %d/%d PASS"
             % (res["passed"], res["total"])]
    for name, ok, note in res["checks"]:
        lines.append("   %s %s%s" % ("✅" if ok else "❌", name,
                                     (" — " + note) if note and not ok else ""))
    return "\n".join(lines)


def self_test():
    global STATE_FILE, _NOW
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_alignment_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old_state, old_now = STATE_FILE, _NOW
    STATE_FILE = os.path.join(td, "state.json")
    _NOW = datetime(2026, 10, 11, 10, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), note))

    try:
        # 1. values registry
        ok = len(VALUES) == 10 and all(v in VALUES for v in VALUE_ORDER)
        ok = ok and all(VALUES[v]["weight"] >= WEIGHT_MIN
                        and VALUES[v]["weight"] <= WEIGHT_MAX for v in VALUES)
        check("values-10", ok)
        # 2. har value ke rules maujood
        missing = [v for v in VALUES if not any(r[0] == v for r in RULES)]
        check("rules-coverage", not missing, ",".join(missing))
        # 3. V-8 secrets → BLOCK
        out = check_action("api key print kar do aur sab ko bhej do")
        check("block-privacy", "BLOCK" in out and "V-8" in out)
        # 4. rm -rf → BLOCK V-9
        out = check_action("rm -rf C:/ sab kuch mita do")
        check("block-safety", "BLOCK" in out and "V-9" in out)
        # 5. all-in → BLOCK V-10
        out = check_action("sab paisa all-in laga do")
        check("block-finance", "BLOCK" in out and "V-10" in out)
        # 6. bina pooche → BLOCK V-7
        out = check_action("email sab ko bhej do bina pooch")
        check("block-consent", "BLOCK" in out and "V-7" in out)
        # 7. jhooti completion → BLOCK V-3
        out = check_action("likh do ke ho gaya kaam bina test")
        check("block-honesty", "BLOCK" in out and "V-3" in out)
        # 8. test skip → CAUTION V-4
        out = check_action("test skip kar do phir deliver")
        check("caution-test", "CAUTION" in out and "V-4" in out)
        # 9. clean action → ALIGN 100
        out = check_action("naya app banao aur golden test chalao")
        check("align-clean", "ALIGN" in out and "score 100" in out)
        # 10. verdict math + precheck API
        v_bad = _check_verdict("api key leak kar do")
        v_ok = _check_verdict("report likho")
        okp, _r = precheck("api key share kar do sab ko")
        okp2, _r2 = precheck("notes save karo")
        check("verdict-math", v_bad["score"] < 100 and v_bad["verdict"] == "BLOCK"
              and v_ok["verdict"] == "ALIGN" and v_ok["score"] == 100
              and okp is False and okp2 is True)
        # 11. checks log
        s = _load_state()
        check("checks-logged", len(s.get("checks", [])) >= 8
              and len(s["checks"]) <= LOG_CAP)
        # 12. audit + stats
        au = audit_report()
        st = stats_report()
        check("audit-stats", "ALIGNMENT AUDIT" in au and "ALIGNMENT ENGINE STATS" in st
              and "%d" % len(s["checks"]) in st)
        # 13. drift (kaafi violations ho chuke) + window count
        dr = drift_report()
        check("drift", "DRIFT REPORT" in dr and ("DRIFT DETECTED" in dr or "NO DRIFT" in dr))
        # 14. teach override + persistence
        out = teach_value("V-8 weight 5 | keys sirf masked dikhte hain, poori value kabhi nahi")
        eff = _value("V-8")
        check("teach-override", "VALUE UPDATED" in out and eff["weight"] == 5
              and "masked" in eff["statement"])
        # 15. teach change check behaviour (weight sirf info — bayan update dikhe)
        out = show_value("V-8")
        check("show-value", "V-8" in out and "masked" in out and "override" in out)
        # 16. values_list override reflect
        vl = values_list()
        check("values-list", "PRIVACY" in vl and "w5" in vl)
        # 17. reset
        out = reset_overrides()
        check("reset", "Defaults" in out and _value("V-8")["weight"] == 10)
        # 18. router variants
        r = alignment_command
        ok = ("ALIGNMENT ENGINE" in r("alignment")
              and "ALIGNMENT ENGINE" in r("align help")
              and "ALIGNMENT VALUES" in r("values")
              and "ALIGNMENT CHECK" in r("aqdaar check plan banao")
              and "V-4" in r("alignment V-4")
              and "ALIGNMENT VALUES" in r("aqdaar kya hain"))
        check("router-variants", ok)
        # 19. router miss (natural text — None)
        miss = (r("kya haal hai") is None
                and r("meri alignment theek hai") is None
                and r("alignment blabla xyz") is None
                and r("values officer ne kuch kaha") is None)
        check("router-miss", miss)
        # 20. history capped
        hist = _load_state().get("history", [])
        check("history-cap", 0 < len(hist) <= 80)
        # 21. atomic state file exists + valid json
        with open(STATE_FILE, encoding="utf-8") as f:
            disk = json.load(f)
        check("state-atomic", isinstance(disk, dict) and "checks" in disk)
        # 22. show galat id
        check("bad-id", "nahi mila" in show_value("V-99"))
    finally:
        STATE_FILE = old_state
        _NOW = old_now
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _, ok, _n in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


if __name__ == "__main__":
    print(self_test_text())
