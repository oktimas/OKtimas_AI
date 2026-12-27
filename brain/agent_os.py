# -*- coding: utf-8 -*-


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

"""
AGENT OS — Personal Agent Layer + Swarm Mesh (task #77)
========================================================
OKTIMAS ke andar apna chhota "agent operating system":

1. PERSONAL AGENTS — Hassan ke apne agents (profiles): role templates
   (coder/researcher/analyst/planner/security/writer/teacher/trader/
   generic), hire/fire/pause/resume/persona, har profile ka apna
   persona brief + caps + task stats.

2. SWARM MESH — tasks ka DAG (dependencies ke saath) + WAVE PLANNER:
   topological waves (Kahn layering — deterministic), cycle detection
   (path ke saath refuse/report), ready/stuck lists, dispatch → done/fail
   flow jisme done hone par dependents NEWLY READY report hote hain.

3. ORDER-GATE — mesh khud execute NAHI karta (zero auto-run): sirf
   plan/assign/dispatch/track. Asli execution alag engines karte hain
   (agent_swarm/backend/agency — Hassan ke command par). 100% offline
   zero-LLM deterministic core (injectable clock, atomic state).

COMMANDS:
    agent os | aos                 — status
    aos hire <naam> [| role]       — naya personal agent (A-1, A-2...)
    aos profiles | profile <t> | persona <t> | <text>
    aos pause <t> | resume <t> | fire <t>
    aos task add <title>           — mesh task (T-1, T-2...)
    aos task assign <T-n> <agent>
    aos task deps <T-n> <T-1,T-2>  — dependencies set (todo me hi)
    aos task dispatch <T-n>        — deps done + agent assigned par
    aos task done <T-n> [| note]   — dependents newly-ready report
    aos task fail <T-n> [| note]
    aos task <T-n> | tasks | ready | plan | waves
    aos stats | history | audit | selftest | help
"""

import json
import os
import tempfile
from datetime import datetime

BRAIN = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BRAIN, "agent_os_state.json")

_NOW = None

ROLE_TEMPLATES = {
    "coder": {"persona": "Senior software engineer — clean code, tests, minimal diffs",
              "caps": ["coding", "debug", "tests"]},
    "researcher": {"persona": "Deep researcher — sources, citations, freshness",
                   "caps": ["research", "web", "citations"]},
    "analyst": {"persona": "Data analyst — CSV/Excel, charts, insights",
                "caps": ["data", "charts"]},
    "planner": {"persona": "Strategic planner — decomposition, dependencies, risk",
                "caps": ["planning", "mission"]},
    "security": {"persona": "Security agent — guardrails, secrets, injection defense",
                 "caps": ["security", "audit"]},
    "writer": {"persona": "Content writer — Roman Urdu/English, tone matching",
               "caps": ["writing", "docs"]},
    "teacher": {"persona": "Teacher/tutor — step-by-step, examples",
                "caps": ["learning", "explain"]},
    "trader": {"persona": "Market analyst — signals, risk management (paper first)",
               "caps": ["trading", "risk"]},
    "generic": {"persona": "General-purpose OKTIMAS agent", "caps": ["text"]},
    "crawl4ai": {"persona": "Web crawler — LLM-friendly content extraction from URLs",
                 "caps": ["crawl", "extract", "memory"]},
    "gpt_researcher": {"persona": "Autonomous web researcher — comprehensive research using retrievers",
                       "caps": ["research", "web", "citations", "memory"]},
}

_ST = {"todo": "⚪", "doing": "🏃", "done": "✅", "failed": "❌"}
_AST = {"active": "🟢", "paused": "⏸️"}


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
        s.setdefault("agents", {})
        s.setdefault("tasks", {})
        s.setdefault("history", [])
        s.setdefault("next_agent", 1)
        s.setdefault("next_task", 1)
        return s
    except Exception as _e:
        return {"agents": {}, "tasks": {}, "history": [], "next_agent": 1,
                "next_task": 1}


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
    s["history"] = s["history"][-100:]


# ---------------------------------------------------------------
# LOOKUP HELPERS
# ---------------------------------------------------------------
def _norm_tid(t):
    x = str(t or "").strip().upper()
    if not x:
        return ""
    if x.startswith("T-"):
        return x
    if x.startswith("T"):
        x = x[1:].lstrip("-")
    return "T-" + x


def _find_agent(s, target):
    t = str(target or "").strip()
    if not t:
        return None, None
    tid = t.upper()
    if tid.startswith("A-") and tid in s["agents"]:
        return tid, s["agents"][tid]
    for aid, a in s["agents"].items():
        if a["name"].lower() == t.lower():
            return aid, a
    return None, None


def _find_task(s, target):
    tid = _norm_tid(target)
    if tid and tid in s["tasks"]:
        return tid, s["tasks"][tid]
    return None, None


# ---------------------------------------------------------------
# AGENTS (personal layer)
# ---------------------------------------------------------------
def hire(name, role=""):
    nm = str(name or "").strip()
    if len(nm) < 2:
        return "❌ Naam chhota. Misal: aos hire 'Bilal' | coder"
    s = _load_state()
    if _find_agent(s, nm)[0]:
        return "❌ '%s' pehle se agent hai." % nm
    r = str(role or "").strip().lower() or "generic"
    if r not in ROLE_TEMPLATES:
        r = "generic"
    aid = "A-%d" % int(s.get("next_agent", 1))
    s["next_agent"] = int(s.get("next_agent", 1)) + 1
    tpl = ROLE_TEMPLATES[r]
    s["agents"][aid] = {
        "id": aid, "name": nm, "role": r, "persona": tpl["persona"],
        "caps": list(tpl["caps"]), "status": "active", "notes": "",
        "created": _iso(), "tasks_done": 0}
    _log(s, "hire", "%s %s (%s)" % (aid, nm, r))
    _save_state(s)
    return ("🖥️ AGENT HIRED: %s '%s' (role: %s)\n   Persona: %s\n   Caps: %s\n"
            "   → Kaam do: aos task add <title>, phir aos task assign <T-n> %s"
            % (aid, nm, r, tpl["persona"], ", ".join(tpl["caps"]), aid))


def fire(target):
    s = _load_state()
    aid, a = _find_agent(s, target)
    if not aid:
        return "❌ Agent nahi mila (aos profiles)"
    busy = [tid for tid, t in s["tasks"].items()
            if t.get("agent") == aid and t["status"] in ("todo", "doing")]
    if busy:
        return ("❌ %s ke %d active tasks hain (%s) — pehle done/fail karo "
                "(safety: chalta kaam adhoora nahi chhodte)."
                % (aid, len(busy), ", ".join(sorted(busy))))
    del s["agents"][aid]
    _log(s, "fire", "%s %s" % (aid, a["name"]))
    _save_state(s)
    return "🔥 AGENT FIRED: %s '%s' (registry se hata)" % (aid, a["name"])


def set_status(target, status):
    s = _load_state()
    aid, a = _find_agent(s, target)
    if not aid:
        return "❌ Agent nahi mila (aos profiles)"
    a["status"] = status
    _log(s, "status", "%s -> %s" % (aid, status))
    _save_state(s)
    return "%s AGENT %s: %s ab %s" % (_AST[status], aid, a["name"], status)


def set_persona(target, text):
    s = _load_state()
    aid, a = _find_agent(s, target)
    if not aid:
        return "❌ Agent nahi mila (aos profiles)"
    txt = str(text or "").strip()
    if not txt:
        return "❌ Format: aos persona <agent> | <bayan>"
    a["persona"] = txt[:300]
    _log(s, "persona", aid)
    _save_state(s)
    return "✎ PERSONA UPDATED: %s '%s'\n   %s" % (aid, a["name"], a["persona"])


def profile_report(target):
    s = _load_state()
    aid, a = _find_agent(s, target)
    if not aid:
        return "❌ Agent nahi mila (aos profiles)"
    mine = sorted(tid for tid, t in s["tasks"].items() if t.get("agent") == aid)
    lines = ["%s PROFILE %s — '%s' (role: %s | %s)"
             % (_AST.get(a["status"], "•"), aid, a["name"], a["role"], a["status"]),
             "   Persona: %s" % a["persona"],
             "   Caps: %s" % ", ".join(a["caps"]),
             "   Created: %s | Tasks done: %d" % (a["created"], a["tasks_done"])]
    if mine:
        lines.append("   Tasks (%d):" % len(mine))
        for tid in mine:
            t = s["tasks"][tid]
            lines.append("      %s %s %s" % (_ST.get(t["status"], "•"), tid, t["title"]))
    else:
        lines.append("   Tasks: koi nahi")
    return "\n".join(lines)


def profiles_report():
    s = _load_state()
    ags = s["agents"]
    if not ags:
        return ("🖥️ Koi personal agent nahi. Banao: aos hire 'Bilal' | coder\n"
                "   Roles: %s" % ", ".join(sorted(ROLE_TEMPLATES)))
    lines = ["🖥️ PERSONAL AGENTS (%d):" % len(ags)]
    for aid in sorted(ags, key=lambda x: int(x.split("-")[1])):
        a = ags[aid]
        n = sum(1 for t in s["tasks"].values()
                if t.get("agent") == aid and t["status"] in ("todo", "doing"))
        lines.append("   %s %s '%s' — %s | caps: %s | active tasks: %d"
                     % (_AST.get(a["status"], "•"), aid, a["name"], a["role"],
                        ",".join(a["caps"]), n))
    return "\n".join(lines)


# ---------------------------------------------------------------
# MESH (tasks + DAG)
# ---------------------------------------------------------------
def task_add(title):
    ttl = str(title or "").strip()
    if len(ttl) < 2:
        return "❌ Title chhota. Misal: aos task add 'API docs likho'"
    s = _load_state()
    tid = "T-%d" % int(s.get("next_task", 1))
    s["next_task"] = int(s.get("next_task", 1)) + 1
    s["tasks"][tid] = {"id": tid, "title": ttl[:200], "agent": "",
                       "deps": [], "status": "todo", "notes": "",
                       "created": _iso(), "done_ts": ""}
    _log(s, "task-add", "%s %s" % (tid, ttl[:60]))
    _save_state(s)
    return ("📋 TASK %s added: %s\n   → aos task assign %s <agent> | deps %s T-1,T-2 | "
            "dispatch %s" % (tid, ttl[:80], tid, tid, tid))


def task_assign(tid_raw, agent_raw):
    s = _load_state()
    tid, t = _find_task(s, tid_raw)
    if not tid:
        return "❌ Task nahi mila (aos tasks)"
    if t["status"] != "todo":
        return "❌ %s %s hai — dispatch ke baad agent nahi badalta (pehle fail karo)." % (tid, t["status"])
    aid, a = _find_agent(s, agent_raw)
    if not aid:
        return "❌ Agent nahi mila (aos profiles)"
    if a["status"] != "active":
        return "❌ %s abhi paused hai — aos resume %s" % (aid, aid)
    t["agent"] = aid
    _log(s, "assign", "%s -> %s" % (tid, aid))
    _save_state(s)
    return "👤 ASSIGNED: %s → %s '%s' (%s)" % (tid, aid, a["name"], t["title"][:60])


def task_deps(tid_raw, deps_raw):
    s = _load_state()
    tid, t = _find_task(s, tid_raw)
    if not tid:
        return "❌ Task nahi mila (aos tasks)"
    if t["status"] != "todo":
        return "❌ %s %s hai — deps sirf todo me set hote hain." % (tid, t["status"])
    deps = [d.strip() for d in str(deps_raw or "").replace(",", " ").split() if d.strip()]
    out = [_norm_tid(d) for d in deps]
    if tid in out:
        return "❌ Khud par dependency nahi hoti (%s)." % tid
    for d in out:
        if d not in s["tasks"]:
            return "❌ Dep %s maujood nahi (aos tasks)" % d
    t["deps"] = sorted(set(out))
    _log(s, "deps", "%s <- %s" % (tid, ",".join(t["deps"]) or "none"))
    _save_state(s)
    if not t["deps"]:
        return "🔗 DEPS CLEARED: %s (ab independent)" % tid
    return "🔗 DEPS SET: %s pehle %s khatam hone chahiye" % (tid, ", ".join(t["deps"]))


def _pending_deps(s, t):
    return [d for d in t["deps"]
            if d in s["tasks"] and s["tasks"][d]["status"] != "done"]


def task_dispatch(tid_raw):
    s = _load_state()
    tid, t = _find_task(s, tid_raw)
    if not tid:
        return "❌ Task nahi mila (aos tasks)"
    if t["status"] != "todo":
        return "❌ %s abhi %s hai." % (tid, t["status"])
    if not t["agent"]:
        return "❌ %s unassigned hai — aos task assign %s <agent>" % (tid, tid)
    a = s["agents"].get(t["agent"])
    if not a or a["status"] != "active":
        return "❌ Agent %s active nahi (aos profiles)" % (t.get("agent") or "?")
    pend = _pending_deps(s, t)
    if pend:
        return ("❌ %s ruka hai — pehle khatam karo: %s\n"
                "   (dekho: aos task %s)" % (tid, ", ".join(pend), pend[0]))
    t["status"] = "doing"
    _log(s, "dispatch", tid)
    _save_state(s)
    return ("🏃 DISPATCHED: %s → %s '%s'\n   Kaam: %s\n"
            "   Ab asli execution alag engine se chalao (swarm/backend) — mesh sirf track karta hai."
            % (tid, a["id"], a["name"], t["title"][:80]))


def _newly_ready(s):
    out = []
    for tid, t in s["tasks"].items():
        if t["status"] == "todo" and t["agent"] and not _pending_deps(s, t):
            out.append(tid)
    return sorted(out)


def task_done(tid_raw, note=""):
    s = _load_state()
    tid, t = _find_task(s, tid_raw)
    if not tid:
        return "❌ Task nahi mila (aos tasks)"
    if t["status"] == "done":
        return "❌ %s pehle hi done hai." % tid
    if t["status"] == "failed":
        return "❌ %s failed hai — naya task banao (history me record hai)." % tid
    if t["status"] != "doing":
        return "❌ %s abhi todo hai — pehle dispatch karo (aos task dispatch %s)" % (tid, tid)
    t["status"] = "done"
    t["done_ts"] = _iso()
    if note:
        t["notes"] = str(note)[:200]
    a = s["agents"].get(t["agent"])
    if a:
        a["tasks_done"] = int(a.get("tasks_done", 0)) + 1
    ready = [x for x in _newly_ready(s) if x != tid]
    _log(s, "done", "%s (%s)" % (tid, ",".join(ready) if ready else "-"))
    _save_state(s)
    lines = ["✅ TASK DONE: %s — %s" % (tid, t["title"][:80])]
    if a:
        lines.append("   Agent: %s '%s' (ab %d done)" % (a["id"], a["name"], a["tasks_done"]))
    if ready:
        lines.append("   🚀 NEWLY READY: %s — ab dispatch kar sakte ho" % ", ".join(ready))
    else:
        lines.append("   Aage koi task ready nahi (aos ready dekho)")
    return "\n".join(lines)


def task_fail(tid_raw, note=""):
    s = _load_state()
    tid, t = _find_task(s, tid_raw)
    if not tid:
        return "❌ Task nahi mila (aos tasks)"
    if t["status"] not in ("doing", "todo"):
        return "❌ %s abhi %s hai." % (tid, t["status"])
    t["status"] = "failed"
    t["notes"] = str(note or "fail")[:200]
    _log(s, "fail", tid)
    _save_state(s)
    stuck = sorted(x for x, y in s["tasks"].items()
                   if y["status"] in ("todo", "doing") and tid in y.get("deps", []))
    out = ["❌ TASK FAILED: %s — %s" % (tid, t["title"][:70])]
    if stuck:
        out.append("   ⚠️ Is par dependent ruk gaye: %s (naya plan chahiye)" % ", ".join(stuck))
    return "\n".join(out)


def task_report(tid_raw):
    s = _load_state()
    tid, t = _find_task(s, tid_raw)
    if not tid:
        return "❌ Task nahi mila (aos tasks)"
    ag = t["agent"]
    a = s["agents"].get(ag)
    lines = ["%s TASK %s: %s" % (_ST.get(t["status"], "•"), tid, t["title"]),
             "   Status: %s | Agent: %s" % (t["status"], "%s '%s'" % (ag, a["name"]) if a else "unassigned"),
             "   Deps: %s%s" % (", ".join(t["deps"]) or "koi nahi",
                               " (pending: %s)" % ", ".join(_pending_deps(s, t)) if _pending_deps(s, t) else ""),
             "   Created: %s%s" % (t["created"], " | Done: " + t["done_ts"] if t["done_ts"] else "")]
    if t["notes"]:
        lines.append("   Note: %s" % t["notes"])
    return "\n".join(lines)


def tasks_report():
    s = _load_state()
    ts = s["tasks"]
    if not ts:
        return "📋 Mesh khali. Banao: aos task add '<title>'"
    counts = {}
    for t in ts.values():
        counts[t["status"]] = counts.get(t["status"], 0) + 1
    lines = ["🕸️ SWARM MESH TASKS (%d): %s"
             % (len(ts), " | ".join("%s %s %d" % (_ST.get(k, "•"), k, v)
                                    for k, v in sorted(counts.items())))]
    for tid in sorted(ts, key=lambda x: int(x.split("-")[1])):
        t = ts[tid]
        a = s["agents"].get(t["agent"])
        who = ("→ " + a["name"]) if a else ""
        dep = (" [deps: %s]" % ",".join(t["deps"])) if t["deps"] else ""
        lines.append("   %s %s %s %s%s" % (_ST.get(t["status"], "•"), tid, t["title"][:58], who, dep))
    return "\n".join(lines)


def _waves(s):
    """Kahn layering — deterministic waves + stuck (cycle/failed-dep).
    Failed tasks wave nahi bante magar dependents ko BLOCK karte hain."""
    tasks = s["tasks"]
    done = set(tid for tid, t in tasks.items() if t["status"] == "done")
    remaining = {tid: set(d for d in t["deps"] if d in tasks)
                 for tid, t in tasks.items()
                 if t["status"] in ("todo", "doing")}
    waves = []
    while remaining:
        layer = sorted(tid for tid, deps in remaining.items() if not (deps - done))
        if not layer:
            break
        waves.append(layer)
        done |= set(layer)
        for tid in layer:
            del remaining[tid]
    return waves, remaining


def _find_cycle(remaining):
    color = {}
    stack = []

    def dfs(u):
        color[u] = 1
        stack.append(u)
        for v in sorted(remaining.get(u, ())):
            if v not in remaining:
                continue
            if color.get(v, 0) == 1:
                i = stack.index(v)
                return stack[i:] + [v]
            if color.get(v, 0) == 0:
                r = dfs(v)
                if r:
                    return r
        color[u] = 2
        stack.pop()
        return None

    for u in sorted(remaining):
        if color.get(u, 0) == 0:
            r = dfs(u)
            if r:
                return r
    return None


def waves_report():
    s = _load_state()
    if not s["tasks"]:
        return "🕸️ Mesh khali. Banao: aos task add '<title>'"
    waves, stuck = _waves(s)
    lines = ["🌊 SWARM MESH WAVES (DAG plan):"]
    for i, layer in enumerate(waves, 1):
        lines.append("   WAVE %d (%d tasks):" % (i, len(layer)))
        for tid in layer:
            t = s["tasks"][tid]
            a = s["agents"].get(t["agent"])
            lines.append("      %s %s %s %s" % (_ST.get(t["status"], "•"), tid,
                                                t["title"][:52],
                                                ("→ " + a["name"]) if a else "(unassigned)"))
    if stuck:
        cyc = _find_cycle(stuck)
        lines.append("   ⛔ STUCK (%d):" % len(stuck))
        for tid in sorted(stuck):
            t = s["tasks"][tid]
            fails = [d for d in t["deps"] if d in s["tasks"]
                     and s["tasks"][d]["status"] == "failed"]
            why = ("dep fail: " + ", ".join(fails)) if fails else "cycle/dep problem"
            lines.append("      ❌ %s %s (%s)" % (tid, t["title"][:48], why))
        if cyc:
            lines.append("   🔄 CYCLE MILA: %s" % " → ".join(cyc))
    else:
        lines.append("   ✅ Koi stuck task nahi — poora mesh chal sakta hai.")
    return "\n".join(lines)


def ready_report():
    s = _load_state()
    ready = _newly_ready(s)
    doing = sorted(t for t, x in s["tasks"].items()
                   if x["status"] == "doing")
    lines = ["🚀 MESH READY — ab kya chal sakta hai:"]
    if doing:
        lines.append("   🏃 ABHI CHALU: %s" % ", ".join(doing))
    if ready:
        for tid in ready:
            t = s["tasks"][tid]
            a = s["agents"].get(t["agent"])
            lines.append("      ⚪ %s %s → %s" % (tid, t["title"][:55],
                                                  a["name"] if a else "?"))
    elif not doing:
        lines.append("   Koi ready task nahi (aos tasks / aos plan)")
    return "\n".join(lines)


# ---------------------------------------------------------------
# REPORTS
# ---------------------------------------------------------------
def status_report():
    s = _load_state()
    ags, ts = s["agents"], s["tasks"]
    act = sum(1 for a in ags.values() if a["status"] == "active")
    counts = {}
    for t in ts.values():
        counts[t["status"]] = counts.get(t["status"], 0) + 1
    waves, stuck = _waves(s)
    lines = ["🖥️ AGENT OS — Personal Agent Layer + Swarm Mesh:",
             "   Agents : %d (🟢 active %d | ⏸️ paused %d)" % (len(ags), act, len(ags) - act),
             "   Mesh   : %d tasks (%s)" % (
                 len(ts), " | ".join("%s %d" % (k, v) for k, v in sorted(counts.items())) or "khali"),
             "   Waves  : %d | Ready: %d | Stuck: %d" % (
                 len(waves), len(_newly_ready(s)), len(stuck)),
             "   Gate   : mesh sirf PLAN/TRACK karta hai — execution Hassan ke command par (order-gate)",
             "   → profiles | tasks | plan | ready | hire/task add se shuru karo"]
    return "\n".join(lines)


def stats_report():
    s = _load_state()
    roles = {}
    for a in s["agents"].values():
        roles[a["role"]] = roles.get(a["role"], 0) + 1
    lines = ["📊 AGENT OS STATS:",
             "   Agents: %d %s" % (len(s["agents"]),
                                  " | ".join("%s %d" % (k, v) for k, v in sorted(roles.items())) or ""),
             "   Tasks done: %d | agents ke tasks_done: %d"
             % (sum(1 for t in s["tasks"].values() if t["status"] == "done"),
                sum(int(a.get("tasks_done", 0)) for a in s["agents"].values())),
             "   History events: %d" % len(s["history"])]
    return "\n".join(lines)


def history_report():
    s = _load_state()
    h = s["history"]
    if not h:
        return "📭 AGENT OS history khali."
    lines = ["🕘 AGENT OS HISTORY (last %d):" % min(14, len(h))]
    for e in h[-14:]:
        lines.append("   %s [%s] %s" % (e.get("ts"), e.get("kind"), e.get("detail")))
    return "\n".join(lines)


def audit_report():
    return "\n".join([
        "🔎 AGENT OS AUDIT (honest):",
        "   Rule: mesh khud execute NAHI karta — sirf DAG plan/waves/assign/track (order-gate)",
        "   Rule: dispatch = deps done + agent assigned + agent active (warna refuse)",
        "   Rule: done sirf doing se; failed task dubara nahi khulta (naya banao)",
        "   Rule: fire refuse hota hai agar agent ke active tasks hain (adhoora kaam nahi)",
        "   Rule: cycle detect hoke report hoti hai (path ke saath) — kuch chupta nahi",
        "   Execution engines alag hain: agent_swarm / backend / agency (Hassan ke command par)",
    ])


HELP = """🖥️ AGENT OS — Personal Agents + Swarm Mesh (task #77)
   aos | agent os                  — status (shorthand: agent-os)
   aos hire <naam> [| role]        — personal agent (A-1..) | roles: coder/researcher/
                                     analyst/planner/security/writer/teacher/trader/generic
                                     crawl4ai/gpt_researcher
   aos profiles | profile <t> | persona <t> | <bayan>
   aos pause <t> | resume <t> | fire <t>
   aos task add <title>            — mesh task (T-1..)
   aos task assign <T-n> <agent> | deps <T-n> <T-1,T-2>
   aos task dispatch <T-n> | done <T-n> [| note] | fail <T-n> [| note]
   aos task <T-n> | tasks | ready | plan | waves
   aos stats | history | audit | selftest
   Gate: mesh plan/track karta hai, execute nahi — asli kaam swarm/backend se."""


import re as _re

_CMD_RE = _re.compile(r"^(?:agent[\s-]?os|aos)\b\s*(.*)$", _re.I)
_Q_RE = _re.compile(r"^(?:kya|kia|kaise|kaisay|kaun|kon|kab|kahan)\b", _re.I)


def agent_os_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    if low in ("", "status", "report"):
        return status_report()
    if low in ("help", "?"):
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low in ("profiles", "agents"):
        return profiles_report()
    if low in ("tasks", "mesh"):
        return tasks_report()
    if low in ("ready", "next"):
        return ready_report()
    if low in ("plan", "waves", "graph"):
        return waves_report()
    if low in ("stats",):
        return stats_report()
    if low in ("history",):
        return history_report()
    if low in ("audit",):
        return audit_report()
    if low.startswith("hire"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: aos hire <naam> [| role]"
        parts = body.split("|", 1)
        nm = parts[0].strip().strip('"').strip("'")
        role = parts[1].strip() if len(parts) > 1 else ""
        return hire(nm, role)
    if low.startswith("fire"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: aos fire <agent>"
        return fire(body)
    if low.startswith("pause") or low.startswith("resume"):
        steps = rest.split(" ", 1)
        if len(steps) < 2 or not steps[1].strip():
            return "❌ Format: aos pause|resume <agent>"
        return set_status(steps[1].strip(), "paused" if low.startswith("pause") else "active")
    if low.startswith("persona"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if "|" not in body:
            return "❌ Format: aos persona <agent> | <bayan>"
        tgt, txt = body.split("|", 1)
        return set_persona(tgt.strip(), txt.strip())
    if low.startswith("profile"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: aos profile <agent>"
        return profile_report(body)
    if low.startswith("task"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        bl = body.lower()
        if bl.startswith("add "):
            return task_add(body[4:])
        if bl.startswith("assign "):
            parts = body.split(" ", 2)
            if len(parts) < 3:
                return "❌ Format: aos task assign <T-n> <agent>"
            return task_assign(parts[1], parts[2])
        if bl.startswith("deps "):
            parts = body.split(" ", 2)
            if len(parts) < 2:
                return "❌ Format: aos task deps <T-n> <T-1,T-2>"
            return task_deps(parts[1], parts[2] if len(parts) > 2 else "")
        if bl.startswith("dispatch"):
            parts = body.split(" ", 1)
            if len(parts) < 2:
                return "❌ Format: aos task dispatch <T-n>"
            return task_dispatch(parts[1])
        if bl.startswith("done"):
            parts = body.split(" ", 2)
            if len(parts) < 2:
                return "❌ Format: aos task done <T-n> [| note]"
            note = parts[2].lstrip("|").strip() if len(parts) > 2 else ""
            return task_done(parts[1], note)
        if bl.startswith("fail"):
            parts = body.split(" ", 2)
            if len(parts) < 2:
                return "❌ Format: aos task fail <T-n> [| note]"
            note = parts[2].lstrip("|").strip() if len(parts) > 2 else ""
            return task_fail(parts[1], note)
        if body:
            return task_report(body)
        return "❌ Format: aos task add <title> | assign | deps | dispatch | done | fail | <T-n>"
    if _Q_RE.match(rest) and rest:
        return HELP
    return None


# ============================================================
# SELF-TEST (sandboxed)
# ============================================================
def self_test():
    global STATE_FILE, _NOW
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_agent_os_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old_state, old_now = STATE_FILE, _NOW
    STATE_FILE = os.path.join(td, "state.json")
    _NOW = datetime(2026, 10, 11, 12, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), note))

    try:
        # 1. hire + roles
        h = hire("Bilal", "coder")
        s = _load_state()
        check("hire", "A-1" in h and s["agents"]["A-1"]["role"] == "coder"
              and s["agents"]["A-1"]["status"] == "active")
        check("hire-dup", hire("Bilal").startswith("❌"))
        h2 = hire("Sara", "unknown_role")
        check("hire-default-role", "A-2" in h2
              and _load_state()["agents"]["A-2"]["role"] == "generic")
        # 2. profiles + persona + pause/resume
        pr = profiles_report()
        check("profiles", "Bilal" in pr and "Sara" in pr)
        check("persona", "UPDATED" in set_persona("A-1", "FastAPI expert")
              and "FastAPI" in profile_report("Bilal"))
        set_status("A-2", "paused")
        check("pause-resume", "paused" in profile_report("A-2")
              and "active" in set_status("A-2", "active"))
        # 3. tasks + deps validation
        task_add("API banao")
        task_add("Docs likho")
        check("task-add", "T-1" in _load_state()["tasks"] and "T-2" in _load_state()["tasks"])
        check("deps-self", task_deps("T-1", "T-1").startswith("❌"))
        check("deps-ghost", task_deps("T-1", "T-99").startswith("❌"))
        check("deps-ok", "DEPS SET" in task_deps("T-2", "T-1")
              and _load_state()["tasks"]["T-2"]["deps"] == ["T-1"])
        # 4. dispatch guards
        check("dispatch-unassigned", task_dispatch("T-1").startswith("❌"))
        check("assign", "ASSIGNED" in task_assign("T-1", "Bilal")
              and _load_state()["tasks"]["T-1"]["agent"] == "A-1")
        task_assign("T-2", "A-1")
        check("dispatch-deps", task_dispatch("T-2").startswith("❌")
              and "T-1" in task_dispatch("T-2"))
        check("dispatch-ok", "DISPATCHED" in task_dispatch("T-1"))
        check("assign-locked", task_assign("T-1", "A-2").startswith("❌"))
        # 5. done → newly ready
        d1 = task_done("T-1")
        check("done-newly-ready", "DONE" in d1 and "T-2" in d1)
        check("done-needs-doing", task_done("T-2").startswith("❌"))
        task_dispatch("T-2")
        d2 = task_done("T-2", "done by test")
        check("done-stats", "DONE" in d2
              and _load_state()["agents"]["A-1"]["tasks_done"] == 2)
        check("done-again", task_done("T-1").startswith("❌"))
        # 6. waves (fresh chain T-3 -> T-4)
        task_add("Step A")
        task_add("Step B")
        task_deps("T-4", "T-3")
        task_assign("T-3", "A-1")
        task_assign("T-4", "A-1")
        w, stuck = _waves(_load_state())
        check("waves", w == [["T-3"], ["T-4"]] and not stuck)
        task_dispatch("T-3")
        task_fail("T-3", "test fail")
        w2, stuck2 = _waves(_load_state())
        check("stuck-failed-dep", "T-4" in stuck2 and _find_cycle(stuck2) is None)
        # 7. cycle detect
        task_add("C1")
        task_add("C2")
        task_deps("T-5", "T-6")
        task_deps("T-6", "T-5")
        w3, stuck3 = _waves(_load_state())
        cyc = _find_cycle(stuck3)
        check("cycle-detect", cyc is not None and "T-5" in cyc and "T-6" in cyc)
        check("waves-report", "CYCLE MILA" in waves_report() and "STUCK" in waves_report())
        # 8. fire guards
        check("fire-busy", fire("A-1").startswith("❌"))
        check("fire-ok", "FIRED" in fire("A-2"))
        # 9. ready + determinism
        rr = ready_report()
        check("ready-report", "MESH READY" in rr or "READY" in rr)
        check("deterministic", waves_report() == waves_report())
        # 10. router variants + guards
        r = agent_os_command
        ok = ("AGENT OS" in r("aos") and "AGENT OS" in r("agent os")
              and "AGENT OS" in r("agent-os") and "PERSONAL AGENTS" in r("aos profiles")
              and "SWARM MESH TASKS" in r("aos tasks") and "AGENT OS" in (r("aos kya hai") or ""))
        ok = ok and r("kya haal hai") is None and r("okp card") is None \
            and r("aos blabla xyz") is None
        check("router", ok)
        # 11. state atomic + stats history audit
        with open(STATE_FILE, encoding="utf-8") as f:
            disk = json.load(f)
        check("state-atomic", "agents" in disk and "tasks" in disk and "history" in disk)
        check("stats-audit", "AGENT OS STATS" in stats_report()
              and "AGENT OS HISTORY" in history_report()
              and "order-gate" in audit_report())
        check("task-report", "TASK T-1" in task_report("T-1") and "done" in task_report("T-1"))
    finally:
        STATE_FILE, _NOW = old_state, old_now
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _n, ok, _nt in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


def self_test_text():
    res = self_test()
    lines = ["🧪 AGENT OS SELF-TEST: %d/%d PASS" % (res["passed"], res["total"])]
    for name, ok, note in res["checks"]:
        lines.append("   %s %s%s" % ("✅" if ok else "❌", name,
                                     (" — " + note) if note and not ok else ""))
    return "\n".join(lines)


if __name__ == "__main__":
    print(self_test_text())
