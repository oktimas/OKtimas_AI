# -*- coding: utf-8 -*-
# ============================================================
# MISSION ENGINE (Frontier-3) — LONG-HORIZON AUTONOMY
# "mahino ke tasks reliably" — OKTIMAS ka wo hissa jo ek bara
# mission (app banao / business / content / exam / fitness...)
# ko mahino tak yaad rakhta hai, chhote steps me todta hai,
# har din ka agla kaam batata hai, pace seekhta hai, atakne par
# khud recover karta hai, aur Hassan ko honest status deta hai.
#
# 100% offline, deterministic, zero-LLM core.
#   - 7 built-in decomposition playbooks + teach-able custom
#   - persistent state (atomic writes — restart ke baad bhi zinda)
#   - dependency-aware next-action engine ("ab kya karo")
#   - pace learning + ETA projection (velocity se)
#   - health: on_track / at_risk / off_track (schedule vs asli)
#   - stall detection (X din se 'doing' me atka) + auto-recovery
#     (task ko 3 micro-steps me todta hai; 3 attempts ke baad
#      Hassan ko escalate — chupke se kuch nahi)
#   - drift guard (mission se bhatakna flag hota hai)
#   - journal / check-in + resume brief ("kahan se shuru karo")
# Commands: mission engine new/list/status/next/start/done/block/
#   unblock/add/checkin/risk/recover/pause/resume/close/playbooks/
#   teach/stats/history/selftest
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
STATE_FILE = os.path.join(BRAIN, "mission_engine_state.json")

STALL_DAYS = 7           # itne din se 'doing' me ho to atka hua
MAX_ATTEMPTS = 3         # itni baar recover ke baad Hassan ko escalate
HISTORY_CAP = 60
SPLIT_N = 3              # recover me kitne micro-steps

# test ke liye injectable "ab ka waqt" (long-horizon offline testable)
_NOW = None

T_TODO, T_DOING, T_DONE, T_BLOCKED = "todo", "doing", "done", "blocked"
S_ACTIVE, S_PAUSED, S_DONE, S_CLOSED = "active", "paused", "done", "closed"


def _now():
    return _NOW or datetime.now()


def _iso(dt=None):
    return (dt or _now()).isoformat(timespec="seconds")


def _parse_dt(s):
    try:
        return datetime.fromisoformat(str(s))
    except Exception as _e:
        return None


# ---------------------------------------------------------------
# PLAYBOOKS — deterministic decomposition templates
# {type: {"kw": [...], "milestones": [(title, [(task, est_days), ...])]}}
# ---------------------------------------------------------------
PLAYBOOKS = {
    "app": {
        "kw": ["app", "website", "web ", "software", "product", "platform",
               "saas", "game", "tool banao", "program", "site"],
        "milestones": [
            ("Research & Spec", [("Masla aur user needs likho", 1),
                                 ("Competitors ka jaiza", 1),
                                 ("MVP features list (max 5)", 1)]),
            ("Design", [("Architecture map", 1),
                        ("UI / screens ka plan", 1)]),
            ("Build", [("Core MVP banao", 5),
                       ("Ek ek feature add karo", 7),
                       ("Polish + error handling", 3)]),
            ("Test", [("Apne tests likho aur chalao", 2),
                      ("Bugs fix + dobara test", 3)]),
            ("Launch", [("Deploy / share karo", 1),
                        ("Feedback lo + next improve", 2)]),
        ],
    },
    "business": {
        "kw": ["business", "shop", "store", "dukan", "startup", "company",
               "karobar", "brand", "dhaba"],
        "milestones": [
            ("Market Check", [("10 log se poocho — kya chahte hain", 3),
                              ("Price aur demand check", 2)]),
            ("Plan", [("Budget banao", 1),
                      ("License / legal check", 2),
                      ("Naam aur location (ya online) decide", 1)]),
            ("Setup", [("Supplier / stock arrange", 3),
                       ("Pricing final karo", 2),
                       ("Setup taiyar karo", 4)]),
            ("Launch", [("Opening / marketing push", 2),
                        ("Pehle 10 customers ka feedback", 3)]),
            ("Grow", [("Reviews aur reputation strong karo", 3),
                      ("Expansion plan (agar chal raha ho)", 5)]),
        ],
    },
    "content": {
        "kw": ["video", "youtube", "channel", "content", "podcast", "blog",
               "reel", "vlog"],
        "milestones": [
            ("Plan", [("Niche + audience decide", 1),
                      ("30-din ka content plan", 1)]),
            ("Setup", [("Gear / software set karo", 2),
                       ("Channel / page banao", 1)]),
            ("Produce", [("Pehla content banao", 2),
                         ("Weekly schedule par 4 pieces", 6)]),
            ("Publish", [("Thumbnail / title / SEO behtar karo", 1),
                         ("Upload + share", 1)]),
            ("Grow", [("Analytics dekho — top video ko double karo", 2),
                      ("Community replies / engage", 3)]),
        ],
    },
    "study": {
        "kw": ["study", "exam", "course", "seekh", "learn", "parhai",
               "university", "certification", "tayari"],
        "milestones": [
            ("Syllabus", [("Pura syllabus list karo", 1),
                          ("Weak / strong areas mark", 1)]),
            ("Schedule", [("Din ke 2 ghante ka plan", 1),
                          ("Deadline se peeche count karke weeks split", 1)]),
            ("Learn", [("Aasan topics cover karo", 5),
                       ("Hard topics par doubles", 7),
                       ("Apne notes banao", 2)]),
            ("Practice", [("Mock test / past papers", 2),
                          ("Ghalatiyon ki list + fix", 2)]),
            ("Revise", [("Final revision round", 2),
                        ("Exam / certification din", 1)]),
        ],
    },
    "fitness": {
        "kw": ["fitness", "sehat", "gym", "weight", "diet", "exercise",
               "health banao", "wazan"],
        "milestones": [
            ("Base", [("Current state measure (weight / energy)", 1),
                      ("Doctor / trainer se basic check", 1)]),
            ("Plan", [("Weekly workout / diet plan", 1),
                      ("Chhota start — 2 hafte ka goal", 1)]),
            ("Execute", [("Pehle 2 hafte rozana", 14),
                         ("Month 1 review + adjust", 1),
                         ("Month 2-3 continue", 60)]),
            ("Track", [("Monthly measure + notes", 1),
                       ("Aadat strong karo (90-din rule)", 30)]),
        ],
    },
    "marketing": {
        "kw": ["marketing", "campaign", "ads", "promote", "audience",
               "followers", "growth"],
        "milestones": [
            ("Audit", [("Ab ki haalat measure karo", 1),
                       ("Target audience likho", 1)]),
            ("Message", [("Core message / offer tayar karo", 1),
                         ("3 creative ideas", 2)]),
            ("Channels", [("2 channels choose karo", 1),
                          ("Budget + schedule fix", 1)]),
            ("Run", [("Campaign chalao — 2 hafte", 14),
                     ("Beech ka result dekho + adjust", 2)]),
            ("Measure", [("Result number me likho", 1),
                         ("Jo chala usko double karo", 1)]),
        ],
    },
    "generic": {
        "kw": [],
        "milestones": [
            ("Samajh", [("Mission ka exact matlab likho", 1),
                        ("Resources + madad karne wale log", 1)]),
            ("Plan", [("Chhote steps me todo (har step 1 din ka)", 2),
                      ("Order / deadline fix", 1)]),
            ("Karo", [("Pehla step aaj shuru karo", 1),
                      ("Rozana aage barho", 10),
                      ("Beech me rukna nahi — checkin karo", 1)]),
            ("Review", [("Result dekho", 1),
                        ("Aage ka faisla", 1)]),
        ],
    },
}
PLAYBOOK_ORDER = ["app", "business", "content", "study", "fitness",
                  "marketing", "generic"]


# ---------------------------------------------------------------
# STATE (atomic writes — restart-survivable)
# ---------------------------------------------------------------
def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if isinstance(s, dict) and "missions" in s:
            return s
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"missions": {}, "next_id": 1, "taught": {}, "pace": {},
            "history": []}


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


def _norm_mid(x):
    x = str(x or "").upper().strip()
    m = _re.match(r"^(?:M-?)?(\d+)$", x)
    return "M-%03d" % int(m.group(1)) if m else x


def _norm_tid(x):
    x = str(x or "").upper().strip()
    m = _re.match(r"^(?:T-?)?(\d+)$", x)
    return "T-%d" % int(m.group(1)) if m else x


# ---------------------------------------------------------------
# DECOMPOSITION
# ---------------------------------------------------------------
def _match_playbook(goal):
    g = " " + str(goal).lower() + " "
    for name, spec in sorted(_load_state().get("taught", {}).items()):
        if name in g or any(k in g for k in spec.get("keywords", [])):
            return name, spec["milestones"]
    for name in PLAYBOOK_ORDER:
        for kw in PLAYBOOKS[name]["kw"]:
            if kw in g:
                return name, PLAYBOOKS[name]["milestones"]
    return "generic", PLAYBOOKS["generic"]["milestones"]


def decompose(goal):
    """Goal → (type, milestones) — 100% deterministic (same goal = same plan)."""
    name, ms = _match_playbook(goal)
    return name, [list(m) for m in ms]


def _build_mission(milestones):
    tid = 0
    deps_chain = None
    ms_out = []
    for mi, (title, tlist) in enumerate(milestones):
        ms_tasks = []
        for t_title, est in tlist:
            tid += 1
            t = {
                "id": "T-%d" % tid, "title": str(t_title),
                "status": T_TODO, "priority": min(5, mi + 1),
                "est_days": float(est), "dep": deps_chain,
                "started": None, "done_ts": None, "attempts": 0,
                "blocked_reason": "", "notes": [],
            }
            ms_tasks.append(t)
            deps_chain = t["id"]
        ms_out.append({"id": "MS-%d" % (mi + 1), "title": str(title),
                       "tasks": ms_tasks})
    return ms_out


# ---------------------------------------------------------------
# LOOKUPS
# ---------------------------------------------------------------
def _all_tasks(mission):
    out = []
    for ms in mission.get("milestones", []):
        out.extend(ms.get("tasks", []))
    return out


def _find_task(mission, tid):
    tid = _norm_tid(tid)
    for ms in mission.get("milestones", []):
        for t in ms.get("tasks", []):
            if t["id"] == tid:
                return t, ms
    return None, None


def _get_mission(state, mid=None):
    missions = state.get("missions", {})
    if mid:
        return missions.get(_norm_mid(mid))
    act = [m for m in missions.values() if m.get("status") == S_ACTIVE]
    if act:
        return act[-1]
    if missions:
        return list(missions.values())[-1]
    return None


def _req_mission(state, mid=None):
    m = _get_mission(state, mid)
    if not m:
        return None, "❌ Koi mission nahi mila. Pehle banao: mission engine new <goal>"
    return m, None


# ---------------------------------------------------------------
# CORE ENGINE
# ---------------------------------------------------------------
def new_mission(goal, deadline=None):
    goal = str(goal or "").strip()
    if len(goal) < 4:
        return "❌ Goal chhota hai. Misal: mission engine new shop ka business banao"
    mtype, milestones = decompose(goal)
    s = _load_state()
    mid = "M-%03d" % int(s.get("next_id", 1))
    s["next_id"] = int(s.get("next_id", 1)) + 1
    mission = {
        "id": mid, "goal": goal, "type": mtype, "status": S_ACTIVE,
        "created": _iso(), "deadline": deadline,
        "origin_tasks": sum(len(x[1]) for x in milestones),
        "milestones": _build_mission(milestones),
        "journal": [], "drift": {"added": 0},
    }
    s["missions"][mid] = mission
    _log(s, "new", "%s [%s] %s" % (mid, mtype, goal[:80]))
    _save_state(s)
    tasks = _all_tasks(mission)
    lines = [
        "🚀 NAYA MISSION: %s — %s" % (mid, goal),
        "   Type: %s playbook | %d milestones | %d tasks (est %.0f din)"
        % (mtype, len(mission["milestones"]), len(tasks),
           sum(t["est_days"] for t in tasks)),
    ]
    if deadline:
        lines.append("   Deadline: %s" % deadline)
    lines.append("   ✅ Mission persist ho gaya — restart ke baad bhi zinda rahega.")
    lines.append("   ▶️ AB KARO: mission engine next")
    return "\n".join(lines)


def next_tasks(mid=None, n=3):
    s = _load_state()
    m, err = _req_mission(s, mid)
    if err:
        return err
    if m["status"] == S_PAUSED:
        return "⏸️ %s PAUSED hai. Chalu karo: mission engine resume" % m["id"]
    if m["status"] in (S_DONE, S_CLOSED):
        return "✅ %s band ho chuka (%s)." % (m["id"], m["status"])
    flat = _all_tasks(m)
    by_id = {t["id"]: t for t in flat}
    doing = [t for t in flat if t["status"] == T_DOING]
    ready = []
    for t in flat:
        if t["status"] != T_TODO:
            continue
        dep = by_id.get(t["dep"]) if t["dep"] else None
        if dep is None or dep["status"] == T_DONE:
            ready.append(t)
        if len(ready) >= n:
            break
    lines = ["🎯 %s — AGLA KAAM (ab karo):" % m["id"]]
    if doing:
        cur = doing[0]
        lines.append("   🔵 ABHI CHALU: %s — %s" % (cur["id"], cur["title"]))
    if ready:
        for t in ready:
            lines.append("   ⬜ %s [prio %d, est %.0fd] %s"
                         % (t["id"], t["priority"], t["est_days"], t["title"]))
    elif not doing:
        blocked = [t for t in flat if t["status"] == T_BLOCKED]
        if blocked:
            lines.append("   ⛔ Sab ruka hua hai — block hatane hain:")
            for t in blocked[:3]:
                lines.append("      %s — %s" % (t["id"], t["blocked_reason"]))
        else:
            lines.append("   ❓ Ready kuch nahi — 'mission engine status' dekho")
    h = health(m)
    lines.append("   %s Health: %s | %d/%d tasks done"
                 % (h["emoji"], h["label"], h["done"], h["total"]))
    return "\n".join(lines)


def _find_task_status(s, mid, tid):
    m, err = _req_mission(s, mid)
    if err:
        return None, None, err
    t, _ms = _find_task(m, tid)
    if not t:
        return m, None, "❌ Task %s nahi mila %s me." % (_norm_tid(tid), m["id"])
    return m, t, None


def start_task(tid, mid=None):
    s = _load_state()
    m, t, err = _find_task_status(s, mid, tid)
    if err:
        return err
    if t["status"] == T_DONE:
        return "✅ %s pehle hi done hai." % t["id"]
    if t["status"] == T_BLOCKED:
        return "⛔ %s blocked hai — pehle: mission engine unblock %s" % (t["id"], t["id"])
    if t["dep"]:
        dep, _ = _find_task(m, t["dep"])
        if dep and dep["status"] != T_DONE:
            return ("⏳ Pehle %s (%s) khatam karo — phir %s shuru karo."
                    % (t["dep"], dep["title"][:50], t["id"]))
    t["status"] = T_DOING
    t["started"] = _iso()
    _log(s, "start", "%s %s" % (m["id"], t["id"]))
    _save_state(s)
    return ("🔵 %s CHALU: %s\n   ⏱️ Ab waqt gin raha hoon. Khatam ho to: mission engine done %s"
            % (t["id"], t["title"], t["id"]))


def done_task(tid, note="", mid=None):
    s = _load_state()
    m, t, err = _find_task_status(s, mid, tid)
    if err:
        return err
    if t["status"] == T_DONE:
        return "✅ %s pehle hi done tha." % t["id"]
    if t["status"] == T_BLOCKED:
        return "⛔ %s blocked hai — pehle unblock karo: mission engine unblock %s" % (t["id"], t["id"])
    t["status"] = T_DONE
    t["done_ts"] = _iso()
    if note:
        t["notes"].append(str(note)[:160])
    flat = _all_tasks(m)
    ndone = sum(1 for x in flat if x["status"] == T_DONE)
    _log(s, "done", "%s %s" % (m["id"], t["id"]))
    _save_state(s)
    lines = ["✅ DONE: %s — %s" % (t["id"], t["title"]),
             "   📊 Progress: %d/%d tasks (%d%%)"
             % (ndone, len(flat), int(100.0 * ndone / max(1, len(flat))))]
    nxt = next_tasks(mid=m["id"], n=1)
    if isinstance(nxt, str) and ("⬜" in nxt or "🔵" in nxt):
        tail = [l for l in nxt.splitlines() if "⬜" in l or "🔵" in l]
        if tail:
            lines.append("   ▶️ AGLA: " + tail[0].strip())
    return "\n".join(lines)


def block_task(tid, reason="", mid=None):
    s = _load_state()
    m, t, err = _find_task_status(s, mid, tid)
    if err:
        return err
    if t["status"] == T_DONE:
        return "✅ %s done hai — block nahi ho sakta." % t["id"]
    t["status"] = T_BLOCKED
    t["blocked_reason"] = str(reason or "wajah likhi nahi")[:120]
    _log(s, "block", "%s %s (%s)" % (m["id"], t["id"], t["blocked_reason"][:60]))
    _save_state(s)
    return "⛔ %s BLOCKED: %s\n   Wajah: %s\n   Hatane ke liye: mission engine unblock %s" \
        % (t["id"], t["title"], t["blocked_reason"], t["id"])


def unblock_task(tid, mid=None):
    s = _load_state()
    m, t, err = _find_task_status(s, mid, tid)
    if err:
        return err
    if t["status"] != T_BLOCKED:
        return "ℹ️ %s blocked nahi tha (status: %s)." % (t["id"], t["status"])
    t["status"] = T_TODO
    t["blocked_reason"] = ""
    _log(s, "unblock", "%s %s" % (m["id"], t["id"]))
    _save_state(s)
    return "🟢 %s ab wapas todo — kar sakte ho: mission engine start %s" % (t["id"], t["id"])


def add_task(title, mid=None):
    title = str(title or "").strip()
    if len(title) < 3:
        return "❌ Task title chhota hai. Misal: mission engine add naya poster banao"
    s = _load_state()
    m, err = _req_mission(s, mid)
    if err:
        return err
    flat = _all_tasks(m)
    target = None
    for ms in m["milestones"]:
        if any(t["status"] != T_DONE for t in ms["tasks"]):
            target = ms
            break
    if target is None:
        target = m["milestones"][-1]
    dep = None
    for cand in reversed(target["tasks"]):
        if cand["status"] != T_BLOCKED:
            dep = cand["id"]
            break
    tid = "T-%d" % (len(flat) + 1)
    newt = {"id": tid, "title": title, "status": T_TODO,
            "priority": min(5, len(m["milestones"])), "est_days": 1.0,
            "dep": dep, "started": None, "done_ts": None,
            "attempts": 0, "blocked_reason": "", "notes": []}
    target["tasks"].append(newt)
    m.setdefault("drift", {"added": 0})["added"] += 1
    _log(s, "add", "%s %s %s" % (m["id"], tid, title[:60]))
    _save_state(s)
    lines = ["➕ %s me naya task: %s — %s (milestone: %s)"
             % (m["id"], tid, title, target["title"])]
    h = health(m)
    if h["drift_flagged"]:
        lines.append("   ⚠️ DRIFT WARNING: %d tasks original plan se zyada — mission se "
                     "bhatak rahe ho? 'mission engine risk' dekho ya goal wapas yaad karo."
                     % h["added"])
    return "\n".join(lines)


# ---------------------------------------------------------------
# HEALTH / PACE / ETA — honest math, no fake progress
# ---------------------------------------------------------------
def health(m):
    flat = _all_tasks(m)
    total = len(flat)
    done = sum(1 for t in flat if t["status"] == T_DONE)
    total_est = sum(t["est_days"] for t in flat) or 1.0
    created = _parse_dt(m.get("created")) or _now()
    elapsed = max(0.0, (_now() - created).total_seconds() / 86400.0)
    expected = min(1.0, elapsed / total_est)
    actual = done / max(1, total)
    if done >= total:
        ratio = 1.0
    elif expected <= 0.02:
        ratio = 1.2
    else:
        ratio = actual / expected
    if m["status"] in (S_DONE,):
        state, emoji, label = "done", "✅", "MISSION COMPLETE"
    elif ratio >= 0.85:
        state, emoji, label = "on_track", "🟢", "ON TRACK"
    elif ratio >= 0.55:
        state, emoji, label = "at_risk", "🟡", "AT RISK"
    else:
        state, emoji, label = "off_track", "🔴", "OFF TRACK"
    remaining = total - done
    vel = done / elapsed if elapsed > 0.05 and done > 0 else 0.0
    if not remaining:
        eta_days = 0.0
    elif vel > 0:
        eta_days = remaining / vel
    else:
        eta_days = None
    deadline_days = None
    dl = _parse_dt(m.get("deadline")) if m.get("deadline") else None
    if dl:
        deadline_days = (dl - _now()).days
        if (eta_days is not None and eta_days > deadline_days
                and state == "on_track"):
            state, emoji, label = "at_risk", "🟡", "AT RISK"
    stalls = []
    for t in flat:
        if t["status"] == T_DOING and t.get("started"):
            st = _parse_dt(t["started"])
            if st and (_now() - st).total_seconds() / 86400.0 > STALL_DAYS:
                stalls.append(t)
    added = m.get("drift", {}).get("added", 0)
    drift_flagged = added >= max(3, int(0.4 * (m.get("origin_tasks") or 1)))
    return {"state": state, "emoji": emoji, "label": label, "ratio": ratio,
            "expected": expected, "actual": actual, "done": done, "total": total,
            "velocity": vel, "eta_days": eta_days, "deadline_days": deadline_days,
            "stalls": stalls, "drift_flagged": drift_flagged, "added": added,
            "elapsed": elapsed, "remaining": remaining}


def _bar(done, total):
    total = max(1, total)
    filled = int(round(10 * done / total))
    return "█" * filled + "░" * (10 - filled)


def progress_line(m):
    h = health(m)
    return "%s %d%% %s [%d/%d]" % (_bar(h["done"], h["total"]),
                                   int(100.0 * h["actual"]), h["emoji"],
                                   h["done"], h["total"])


def status_report(mid=None):
    s = _load_state()
    m, err = _req_mission(s, mid)
    if err:
        return err
    h = health(m)
    lines = [
        "📋 MISSION %s — %s" % (m["id"], m["goal"]),
        "   Type: %s | Status: %s | Banaya: %s"
        % (m["type"], m["status"].upper(), m["created"][:10]),
    ]
    if h["deadline_days"] is not None:
        lines.append("   ⏰ Deadline: %s din baqi (%s)"
                     % (h["deadline_days"], str(m["deadline"])[:10]))
    lines.append("   %s %s — schedule ratio %.2f (expected %.0f%%, asli %.0f%%)"
                 % (h["emoji"], h["label"], h["ratio"],
                    100 * h["expected"], 100 * h["actual"]))
    lines.append("   📊 %s" % progress_line(m))
    if h["velocity"]:
        eta = ("%.0f din" % h["eta_days"]) if h["eta_days"] is not None else "?"
        lines.append("   🚀 Speed: %.2f tasks/din | ETA: %s" % (h["velocity"], eta))
    if h["stalls"]:
        for t in h["stalls"]:
            lines.append("   ⚠️ STALL: %s %d+ din se chalu-atka — recover chalao"
                         % (t["id"], STALL_DAYS))
    if h["drift_flagged"]:
        lines.append("   ⚠️ DRIFT: %d naye tasks original se zyada" % h["added"])
    lines.append("─" * 58)
    by_id = {t["id"]: t for t in _all_tasks(m)}
    for ms in m["milestones"]:
        mdone = sum(1 for t in ms["tasks"] if t["status"] == T_DONE)
        lines.append("  %s %s [%d/%d]" % ("✅" if mdone == len(ms["tasks"]) else "▫️",
                                          ms["title"], mdone, len(ms["tasks"])))
        for t in ms["tasks"]:
            icon = {T_TODO: "⬜", T_DOING: "🔵", T_DONE: "✅", T_BLOCKED: "⛔"}[t["status"]]
            extra = ""
            if (t["dep"] and t["status"] == T_TODO and by_id.get(t["dep"])
                    and by_id[t["dep"]]["status"] != T_DONE):
                extra = " (chalu %s ke baad)" % t["dep"]
            if t["status"] == T_BLOCKED:
                extra = " — %s" % t["blocked_reason"]
            lines.append("     %s %s %s%s" % (icon, t["id"], t["title"], extra))
    if m.get("journal"):
        lines.append("   📔 Last checkin: %s — %s"
                     % (m["journal"][-1]["ts"][:10], m["journal"][-1]["note"][:80]))
    return "\n".join(lines)


def list_missions():
    s = _load_state()
    missions = s.get("missions", {})
    if not missions:
        return "📭 Koi mission nahi. Shuru karo: mission engine new <goal>"
    lines = ["📂 MISSIONS (%d):" % len(missions)]
    for m in missions.values():
        h = health(m)
        dl = (" | ⏰ %d din" % h["deadline_days"]) if h["deadline_days"] is not None else ""
        lines.append("  %s [%s] %s %s%s" % (m["id"], m["status"],
                                            progress_line(m), str(m["goal"])[:48], dl))
    lines.append("   Detail: mission engine status <M-xxx>")
    return "\n".join(lines)


def risk_report(mid=None):
    s = _load_state()
    m, err = _req_mission(s, mid)
    if err:
        return err
    h = health(m)
    lines = [
        "🩺 MISSION RISK REPORT — %s %s" % (m["id"], h["emoji"]),
        "   Health: %s (ratio %.2f)" % (h["label"], h["ratio"]),
        "   Schedule: expected %.0f%% vs asli %.0f%% | elapsed %.0f din"
        % (100 * h["expected"], 100 * h["actual"], h["elapsed"]),
        "   Pace: %.2f tasks/din | Baqi: %d tasks | ETA: %s"
        % (h["velocity"], h["remaining"],
           ("%.0f din" % h["eta_days"]) if h["eta_days"] is not None else "data nahi"),
    ]
    if h["deadline_days"] is not None:
        verdict = ("✅ waqt me" if (h["eta_days"] is None
                                   or h["eta_days"] <= h["deadline_days"])
                   else "🔴 LATE ho sakta hai")
        lines.append("   Deadline: %d din baqi | ETA verdict: %s"
                     % (h["deadline_days"], verdict))
    if h["stalls"]:
        lines.append("   ⚠️ %d task(s) atke hue (>%d din doing): %s"
                     % (len(h["stalls"]), STALL_DAYS,
                        ", ".join(t["id"] for t in h["stalls"])))
    blk = [t for t in _all_tasks(m) if t["status"] == T_BLOCKED
           and not str(t.get("blocked_reason", "")).startswith("recover")]
    if blk:
        lines.append("   ⛔ %d blocked: %s" % (len(blk), ", ".join(t["id"] for t in blk)))
    if h["drift_flagged"]:
        lines.append("   ⚠️ DRIFT: %d extra tasks — original goal: %s"
                     % (h["added"], str(m["goal"])[:60]))
    esc = [t for t in _all_tasks(m) if t.get("attempts", 0) >= MAX_ATTEMPTS
           and t["status"] != T_DONE]
    if esc:
        lines.append("   🆘 ESCALATE to Hassan: %s (%d attempts ke baad bhi hal nahi — "
                     "faisla tumhara)" % (", ".join(t["id"] for t in esc), MAX_ATTEMPTS))
    if not (h["stalls"] or blk or h["drift_flagged"] or esc):
        lines.append("   ✅ Koi bara khatra nahi — clear hai.")
    lines.append("   🔧 Fix chahiye to: mission engine recover")
    return "\n".join(lines)


def checkin(note="", mid=None):
    s = _load_state()
    m, err = _req_mission(s, mid)
    if err:
        return err
    note = str(note or "").strip() or "checkin (bina note)"
    m.setdefault("journal", []).append({"ts": _iso(), "note": note[:300]})
    _log(s, "checkin", "%s %s" % (m["id"], note[:80]))
    _save_state(s)
    lines = ["📔 Checkin likh liya — %s" % m["id"], "", resume_brief(m, s)]
    return "\n".join(lines)


def resume_brief(m=None, s=None):
    """Restart ke baad 'kahan se shuru karo' — poori yaad-dahani ek jagah."""
    s = s or _load_state()
    if m is None:
        m = _get_mission(s)
        if not m:
            return "📭 Koi mission nahi. Shuru karo: mission engine new <goal>"
    h = health(m)
    lines = ["🧠 RESUME BRIEF — %s" % m["id"],
             "   Goal: %s (%s)" % (m["goal"], m["type"]),
             "   %s %s | %s" % (h["emoji"], h["label"], progress_line(m))]
    if m.get("journal"):
        j = m["journal"][-1]
        lines.append("   📔 Pichhla checkin (%s): %s" % (j["ts"][:10], j["note"][:120]))
    if h["stalls"]:
        lines.append("   ⚠️ Atka hua: %s — 'mission engine recover' chalao"
                     % ", ".join(t["id"] for t in h["stalls"]))
    lines.append("")
    lines.append(next_tasks(mid=m["id"], n=3))
    return "\n".join(lines)


# ---------------------------------------------------------------
# RECOVERY — atke kaam ko khud todta hai, escalate bhi karta hai
# ---------------------------------------------------------------
def recover_mission(mid=None):
    s = _load_state()
    m, err = _req_mission(s, mid)
    if err:
        return err
    flat = _all_tasks(m)
    lines = ["🔧 RECOVERY pass — %s" % m["id"]]
    fixed, escalated = 0, 0
    for t in flat:
        stalled = False
        if t["status"] == T_DOING and t.get("started"):
            st = _parse_dt(t["started"])
            if st and (_now() - st).total_seconds() / 86400.0 > STALL_DAYS:
                stalled = True
        if not stalled:
            continue
        t["attempts"] = t.get("attempts", 0) + 1
        if t["attempts"] >= MAX_ATTEMPTS:
            lines.append("   🆘 %s — %d attempts ho gaye, khud hal nahi hua. "
                         "Hassan se poochna zaroori hai (task chhota karo ya rehne do)."
                         % (t["id"], t["attempts"]))
            escalated += 1
            continue
        ms = next(x for x in m["milestones"] if t in x["tasks"])
        base_est = max(0.5, t["est_days"] / SPLIT_N)
        micros = [
            ("%s (chhota 1/%d): sirf pehla hissa" % (t["title"], SPLIT_N), base_est),
            ("%s (chhota 2/%d): main hissa — aur chhota karke" % (t["title"], SPLIT_N), base_est),
            ("%s (chhota 3/%d): verify + khatam" % (t["title"], SPLIT_N), base_est),
        ]
        nbase = len(_all_tasks(m))  # har split par fresh — ID collision nahi
        dep = t["dep"]
        made = []
        for i, (title, est) in enumerate(micros):
            tid = "T-%d" % (nbase + i + 1)
            newt = {"id": tid, "title": title, "status": T_TODO,
                    "priority": t["priority"], "est_days": est, "dep": dep,
                    "started": None, "done_ts": None, "attempts": 0,
                    "blocked_reason": "", "notes": ["recover-split"]}
            made.append(newt)
            dep = tid
        t["status"] = T_BLOCKED
        t["blocked_reason"] = "recover: 3 chhote steps me toda gaya"
        t["notes"].append("recover: split at %s" % _iso())
        idx = ms["tasks"].index(t)
        ms["tasks"][idx + 1: idx + 1] = made
        last_micro = made[-1]["id"]
        for x in _all_tasks(m):
            if x["dep"] == t["id"]:
                x["dep"] = last_micro
        fixed += 1
        lines.append("   🧩 %s toda gaya → %s, %s, %s (ab chhote steps — dobara try karo)"
                     % (t["id"], made[0]["id"], made[1]["id"], made[2]["id"]))
    if fixed or escalated:
        _log(s, "recover", "%s fixed=%d escalated=%d" % (m["id"], fixed, escalated))
        _save_state(s)
    else:
        lines.append("   ✅ Kuch atka hua nahi mila — sab theek.")
    return "\n".join(lines)


# ---------------------------------------------------------------
# LIFECYCLE: pause / resume / close
# ---------------------------------------------------------------
def _set_status(mid, want, s):
    m, err = _req_mission(s, mid)
    if err:
        return err
    if want == "pause":
        if m["status"] != S_ACTIVE:
            return "ℹ️ %s active nahi (status: %s)." % (m["id"], m["status"])
        m["status"] = S_PAUSED
        msg = "⏸️ %s pause ho gaya. Wapas chalu: mission engine resume" % m["id"]
    elif want == "resume":
        if m["status"] != S_PAUSED:
            return "ℹ️ %s paused nahi (status: %s)." % (m["id"], m["status"])
        m["status"] = S_ACTIVE
        msg = "▶️ %s phir CHALU. Agla kaam: mission engine next" % m["id"]
    else:  # close
        flat = _all_tasks(m)
        all_done = all(t["status"] == T_DONE for t in flat)
        m["status"] = S_DONE if all_done else S_CLOSED
        created = _parse_dt(m.get("created")) or _now()
        elapsed = max(0.05, (_now() - created).total_seconds() / 86400.0)
        per_task = elapsed / max(1, len(flat))
        p = s.setdefault("pace", {}).setdefault(m["type"], {"n": 0, "avg_days": 0.0})
        p["n"] += 1
        p["avg_days"] = p["avg_days"] + (per_task - p["avg_days"]) / p["n"]
        msg = ("🏁 %s %s — %d/%d tasks. Pace seekh liya: %s ab %.2f din/task"
               % (m["id"], "COMPLETE ✅" if all_done else "band (adhoore)",
                  sum(1 for t in flat if t["status"] == T_DONE), len(flat),
                  m["type"], p["avg_days"]))
    _log(s, want, m["id"])
    _save_state(s)
    return msg


# ---------------------------------------------------------------
# PLAYBOOKS / TEACH / STATS / HISTORY
# ---------------------------------------------------------------
def playbooks_report():
    s = _load_state()
    lines = ["📚 DECOMPOSITION PLAYBOOKS (offline, deterministic):"]
    for name in PLAYBOOK_ORDER:
        pb = PLAYBOOKS[name]
        nt = sum(len(x[1]) for x in pb["milestones"])
        kw = (" — " + ", ".join(pb["kw"][:6])) if pb["kw"] else " (fallback)"
        pace = s.get("pace", {}).get(name)
        pact = (" | seekha pace: %.2f din/task" % pace["avg_days"]) if pace else ""
        lines.append("   • %s: %d milestones, %d tasks%s%s"
                     % (name, len(pb["milestones"]), nt, kw, pact))
    taught = s.get("taught", {})
    if taught:
        lines.append("   🎓 Tumhare taught playbooks:")
        for name, spec in taught.items():
            nt = sum(len(x[1]) for x in spec["milestones"])
            lines.append("      • %s: %d milestones, %d tasks"
                         % (name, len(spec["milestones"]), nt))
    lines.append("   Naya sikhana: mission engine teach <naam> || MS 1: task a; task b || MS 2: task c")
    return "\n".join(lines)


def teach_playbook(name, spec):
    name = str(name or "").strip().lower()
    if len(name) < 2:
        return "❌ Playbook naam chhota. Misal: mission engine teach kabaadi || Plan: research karo; list banao"
    parts = [p.strip() for p in str(spec).split("||") if p.strip()]
    milestones = []
    for p in parts:
        if ":" not in p:
            return "❌ Har milestone aisa likho: 'MS naam: task 1; task 2' — ye nahi samjha: %s" % p[:60]
        ti, tasks = p.split(":", 1)
        tl = [t.strip() for t in _re.split(r"[;,]", tasks) if t.strip()]
        if not tl:
            return "❌ '%s' me koi task nahi mila." % ti.strip()
        milestones.append((ti.strip(), [(t, 1.0) for t in tl]))
    if not milestones:
        return "❌ Kuch samajh nahi aaya. Format: teach <naam> || MS 1: task a; task b || MS 2: task c"
    s = _load_state()
    s.setdefault("taught", {})[name] = {"keywords": [name], "milestones": milestones}
    nt = sum(len(x[1]) for x in milestones)
    _log(s, "teach", "%s (%d milestones, %d tasks)" % (name, len(milestones), nt))
    _save_state(s)
    return ("🎓 Playbook seekh liya: %s — %d milestones, %d tasks. Ab jis goal me '%s' aayega "
            "us par yehi plan banega." % (name, len(milestones), nt, name))


def stats():
    s = _load_state()
    missions = s.get("missions", {})
    lines = ["📈 MISSION ENGINE STATS", "   Missions: %d total" % len(missions)]
    by = {}
    for m in missions.values():
        by[m["status"]] = by.get(m["status"], 0) + 1
    for k in (S_ACTIVE, S_PAUSED, S_DONE, S_CLOSED):
        if by.get(k):
            lines.append("      %s: %d" % (k, by[k]))
    pace = s.get("pace", {})
    if pace:
        lines.append("   🧠 Seekha hua pace:")
        for name, p in pace.items():
            lines.append("      • %s: %.2f din/task (%d missions se)"
                         % (name, p["avg_days"], p["n"]))
    lines.append("   🎓 Taught playbooks: %d | History events: %d"
                 % (len(s.get("taught", {})), len(s.get("history", []))))
    return "\n".join(lines)


def history_report():
    s = _load_state()
    hist = s.get("history", [])
    if not hist:
        return "📭 Koi history nahi."
    lines = ["🕘 MISSION ENGINE HISTORY (last %d):" % min(20, len(hist))]
    for h in hist[-20:]:
        lines.append("   %s [%s] %s" % (h["ts"][:16], h["kind"], h["detail"][:90]))
    return "\n".join(lines)


# ---------------------------------------------------------------
# COMMAND ROUTER
# ---------------------------------------------------------------
HELP = """🎯 MISSION ENGINE (Frontier-3) — mahino ke missions, reliably:
   mission engine new <goal> [by YYYY-MM-DD]  — naya mission (khud plan banta hai)
   mission engine list                        — saare missions
   mission engine status [M-xxx]              — poora status + task tree
   mission engine next                        — AB KYA KARO (agla kaam)
   mission engine start <T-x> | done <T-x> [note] | block <T-x> [wajah] | unblock <T-x>
   mission engine add <task title>            — naya task (drift check ke saath)
   mission engine checkin [note]              — journal + resume brief
   mission engine risk                        — health/pace/ETA/stall/drift report
   mission engine recover                     — atke kaam khud toda + retry (3 attempts → escalate)
   mission engine pause | resume | close
   mission engine playbooks | teach <naam> || MS: task; task || MS: task
   mission engine stats | history | selftest | help"""

_CMD_RE = _re.compile(r"^(?:mission[\s-]?engine|long[\s-]?mission)\b\s*(.*)$", _re.I)


def _cmd_mid(rest):
    parts = str(rest).split()
    if len(parts) >= 2 and _re.match(r"^(?:M-?)?\d+$", parts[1], _re.I):
        return parts[1]
    return None


def mission_engine_command(text=""):
    m = _CMD_RE.match(str(text or "").strip())
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    if low in ("", "help", "?"):
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low.startswith(("new ", "banao ", "naya ")):
        goal = rest.split(" ", 1)[1].strip()
        deadline = None
        dm = _re.search(r"\bby\s+(\d{4}-\d{2}-\d{2})\s*$", goal, _re.I)
        if dm:
            deadline = dm.group(1)
            goal = goal[:dm.start()].strip()
        return new_mission(goal, deadline)
    if low in ("list", "sab", "missions"):
        return list_missions()
    if low.startswith(("status", "show")):
        return status_report(rest.split(" ", 1)[1] if " " in rest else None)
    if low in ("next", "ab kya", "agla"):
        return next_tasks()
    if low.startswith("start "):
        return start_task(rest.split(" ", 1)[1].strip())
    if low.startswith(("done ", "hogaya ")):
        body = rest.split(" ", 1)[1].strip()
        parts = body.split(" ", 1)
        return done_task(parts[0], parts[1] if len(parts) > 1 else "")
    if low.startswith("block "):
        body = rest.split(" ", 1)[1].strip()
        parts = body.split(" ", 1)
        return block_task(parts[0], parts[1] if len(parts) > 1 else "")
    if low.startswith("unblock "):
        return unblock_task(rest.split(" ", 1)[1].strip())
    if low.startswith("add "):
        return add_task(rest.split(" ", 1)[1].strip())
    if low.startswith("checkin") or low.startswith("check in"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        return checkin(body)
    if low in ("risk", "health") or low.startswith(("risk ", "health ")):
        body = rest.split(" ", 1)[1] if " " in rest else None
        return risk_report(body)
    if low in ("recover", "fix") or low.startswith(("recover ", "fix ")):
        body = rest.split(" ", 1)[1] if " " in rest else None
        return recover_mission(body)
    if low.startswith("pause"):
        return _set_status(_cmd_mid(rest), "pause", _load_state())
    if low.startswith("resume"):
        return _set_status(_cmd_mid(rest), "resume", _load_state())
    if low.startswith("close"):
        return _set_status(_cmd_mid(rest), "close", _load_state())
    if low in ("playbooks", "plans"):
        return playbooks_report()
    if low.startswith("teach"):
        body = rest[len("teach"):].strip()
        if "||" not in body:
            return "❌ Format: mission engine teach <naam> || MS 1: task a; task b || MS 2: task c"
        name, spec = body.split("||", 1)
        return teach_playbook(name.strip(), spec)
    if low in ("stats", "stat"):
        return stats()
    if low in ("history", "hist"):
        return history_report()
    return "❓ Samjha nahi: %s\n\n%s" % (rest[:60], HELP)


# ---------------------------------------------------------------
# SELF-TEST (sandboxed — live state ko chhoota nahi)
# ---------------------------------------------------------------
def self_test_text():
    res = self_test()
    lines = ["🧪 MISSION ENGINE SELF-TEST: %d/%d PASS" % (res["passed"], res["total"])]
    for name, ok, note in res["checks"]:
        lines.append("   %s %s%s" % ("✅" if ok else "❌", name,
                                     (" — " + note) if note and not ok else ""))
    return "\n".join(lines)


def self_test():
    global STATE_FILE, _NOW
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_mission_engine_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old_state, old_now = STATE_FILE, _NOW
    STATE_FILE = os.path.join(td, "state.json")
    _NOW = datetime(2026, 10, 11, 10, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), str(note)[:100]))

    try:
        # 1. playbooks
        check("playbooks>=7", len(PLAYBOOKS) >= 7, "only %d" % len(PLAYBOOKS))
        # 2. decompose deterministic
        d1 = decompose("shop ke liye website banao")
        d2 = decompose("shop ke liye website banao")
        check("decompose-deterministic", d1 == d2)
        # 3. type detection
        t_content, _ = decompose("youtube channel banao aur grow karo")
        t_study, _ = decompose("exam ki tayari karni hai")
        t_x, _ = decompose("kuch aisa jo kabhi na kiya")
        check("type-detect", t_content == "content" and t_study == "study"
              and t_x == "generic", "%s/%s/%s" % (t_content, t_study, t_x))
        # 4. new mission persisted
        new_mission("shop ka business banao")
        s = _load_state()
        check("new-persisted", "M-001" in s.get("missions", {})
              and s["missions"]["M-001"]["status"] == S_ACTIVE)
        m = s["missions"]["M-001"]
        flat = _all_tasks(m)
        # 5. plan size + chain
        check("plan-size", len(m["milestones"]) >= 4 and len(flat) >= 12,
              "%d ms / %d tasks" % (len(m["milestones"]), len(flat)))
        check("dep-chain", flat[0]["dep"] is None
              and flat[1]["dep"] == flat[0]["id"]
              and flat[-1]["dep"] == flat[-2]["id"])
        # 6. next = first task
        check("next-first", "T-1" in next_tasks())
        # 7. start → doing; dependents not ready
        start_task("T-1")
        s = _load_state()
        m = s["missions"]["M-001"]
        t1 = _all_tasks(m)[0]
        check("start-doing", t1["status"] == T_DOING and t1["started"])
        nt7 = next_tasks()
        check("next-while-doing", "ABHI CHALU" in nt7 and "⬜ T-2" not in nt7)
        # 8. dep guard: T-2 T-1 ke bina shuru nahi hota
        check("dep-guard", "Pehle T-1" in start_task("T-2"))
        # 9. done → progress + next advances
        r9 = done_task("T-1")
        s = _load_state()
        m = s["missions"]["M-001"]
        check("done-progress", ("1/%d" % len(_all_tasks(m))) in r9)
        check("done-idempotent", "pehle hi done" in done_task("T-1"))
        check("next-advances", "T-2" in next_tasks())
        # 10. block/unblock
        block_task("T-2", "supplier jawab nahi de raha")
        check("block", "⛔" in next_tasks())
        unblock_task("T-2")
        check("unblock", "T-2" in next_tasks())
        # 11. month simulation → off_track + velocity/eta
        _NOW = datetime(2027, 1, 11, 10, 0, 0)  # 92 din baad
        h = health(_load_state()["missions"]["M-001"])
        check("offtrack-after-months", h["state"] == "off_track",
              "state=%s ratio=%.2f" % (h["state"], h["ratio"]))
        check("velocity-eta", h["velocity"] > 0 and h["eta_days"] is not None)
        # 12. stall detection
        start_task("T-2")
        _NOW = datetime(2027, 1, 21, 10, 0, 0)  # +10 din
        h = health(_load_state()["missions"]["M-001"])
        check("stall-detect", len(h["stalls"]) == 1
              and h["stalls"][0]["id"] == "T-2")
        # 13. recover splits
        before = len(_all_tasks(_load_state()["missions"]["M-001"]))
        rec = recover_mission()
        s = _load_state()
        m = s["missions"]["M-001"]
        after = len(_all_tasks(m))
        t2, _ms = _find_task(m, "T-2")
        check("recover-split", after == before + 3 and t2["status"] == T_BLOCKED
              and t2["attempts"] == 1 and "toda gaya" in rec)
        check("recover-chain",
              any(t["dep"] == "T-%d" % (before + 3) for t in _all_tasks(m)))
        # 14. recover escalate after max attempts
        s = _load_state()
        m2 = s["missions"]["M-001"]
        tx, _ = _find_task(m2, "T-4")
        tx["status"] = T_DOING
        tx["started"] = "2027-01-01T10:00:00"
        tx["attempts"] = MAX_ATTEMPTS - 1
        _save_state(s)
        rec2 = recover_mission()
        check("recover-escalate", "🆘" in rec2 and "T-4" in rec2)
        # 15. drift flag
        for i in range(8):
            add_task("drift test task %d" % (i + 1))
        h = health(_load_state()["missions"]["M-001"])
        check("drift-flag", h["drift_flagged"] is True, "added=%d" % h["added"])
        check("drift-report", "DRIFT" in risk_report())
        # 16. checkin + resume brief
        ck = checkin("half kaam ho gaya, supplier mil gaya")
        check("checkin", "RESUME BRIEF" in ck and "supplier mil gaya" in ck)
        # 17. deadline health
        m3 = new_mission("app banao", deadline="2027-02-20")
        mid3 = _re.search(r"M-\d+", m3).group(0)
        _NOW = datetime(2027, 2, 15, 0, 0, 0)
        h3 = health(_load_state()["missions"][mid3])
        check("deadline-tracked", h3["deadline_days"] is not None
              and h3["deadline_days"] == 5, "dd=%s" % h3["deadline_days"])
        # 18. teach playbook
        tp = teach_playbook("kabaadi", " Plan: research karo; list banao || Setup: dukan set karo")
        t_k, d_k = decompose("kabaadi ka kaam shuru karo")
        check("teach-uses", "seekh liya" in tp and t_k == "kabaadi" and len(d_k) == 2)
        # 19. pause/resume/close + pace learning
        _NOW = datetime(2027, 3, 1, 10, 0, 0)
        p1 = mission_engine_command("mission engine pause M-002")
        r1 = mission_engine_command("mission engine resume M-002")
        c1 = mission_engine_command("mission engine close M-002")
        s = _load_state()
        check("lifecycle", "⏸️" in p1 and "▶️" in r1 and "band" in c1
              and "pace" in c1.lower())
        check("pace-learned", "app" in s.get("pace", {}))
        # 20. router variants + miss
        ok_r = all(mission_engine_command(x) is not None for x in
                   ["mission engine", "mission engine list", "mission-engine stats",
                    "Long mission history"])
        miss = (mission_engine_command("mission set naya") is None
                and mission_engine_command("mera mission kya hai") is None
                and mission_engine_command("khaana khaya?") is None)
        check("router", ok_r and miss)
        # 21. stats + history capped
        st = stats()
        hist = _load_state().get("history", [])
        check("stats-history", "MISSION ENGINE STATS" in st
              and 0 < len(hist) <= HISTORY_CAP)
    finally:
        STATE_FILE = old_state
        _NOW = old_now
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _, ok, _n in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


if __name__ == "__main__":
    print(self_test_text())
