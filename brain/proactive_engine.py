"""
OKTIMAS PROACTIVE AGENCY ENGINE v2.0 — PHASE C EDITION (Oct 2026)
======================================================================
Hassan ka hukam: "AI wait na kare — khud dekhe ke kya chal raha hai,
masla pehchane, aur batae 'ye tha, maine ye kiya'."

v1.0: BACKGROUND WATCHMAN (8 monitors, safe-fix only, warn+prescribe)
v2.0 PHASE C — duniya ka sab se bara proactive engine:
  9. wellbeing_nudge   — biometrics ke snapshots se (camera khud NAHI
                         kholta) — stress/mood low ho to caring nudge
  + LLM ADVICE on every alert — daemon thread, watchman slow nahi hota,
    har event pe Roman Urdu me 2-line assessment + immediate step
    (rate-limit 90s; LLM dead ho to static prescription hi rehti hai)
  + DAILY BRIEFING — 'proactive briefing' / 'daily briefing':
    SEHAT (ram/disk/battery) + DIL (last biometric mood) + KAAM (backend
    tasks) + WATCHMAN events + LLM se EK motivating mashwara

MONITORS (9, har one lightweight, timeout-safe):
  1. ram_pressure   2. disk_low      3. cpu_sustained
  4. battery_critical 5. backend_stuck 6. port_conflict
  7. zombie_python  8. onedrive_sync 9. wellbeing_nudge

SAFETY (ORDER-GATE): kuch DESTRUCTIVE auto nahi — sirf warn + prescribe.
Reports: 'proactive status' / 'events' / 'briefing' / start|stop
"""
import os
import json
import time
import threading
import subprocess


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


import psutil

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

STATE = {
    "running": False,
    "thread": None,
    "interval": 120,          # seconds between sweeps
    "checks_done": 0,
    "events": [],             # recent events (max 50)
    "started_at": None,
}
_MAX_EVENTS = 50
_WELLBEING_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "wellbeing.json")
_WELLBEING_GAP = 3600         # se zyada wellbeing nudge nahi (1/hr)
_ADVICE_GAP = 90              # LLM advice calls ke beech min gap (s)
_BRIEFING_GAP = 300           # briefing cooldown (s)

# consecutive-hit counters (debounce — ek hichki par alarm nahi)
_hits = {}
_last_nudge = [0.0]
_last_advice = [0.0]
_last_briefing = [0.0]


def _log_event(kind, message, action="warn"):
    ev = {"ts": time.strftime("%H:%M:%S"), "kind": kind,
          "message": message, "action": action}
    STATE["events"].append(ev)
    STATE["events"] = STATE["events"][-_MAX_EVENTS:]
    try:
        print(f"\n[Proactive] ⚡ {kind}: {message}" + (f" → {action}" if action != "warn" else ""))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    _spawn_advice(ev)


def _spawn_advice(ev):
    """LLM se chhota assessment — daemon thread me, watchman block nahi
    hota. Rate-limited; failure par kuch nahi bigarta."""
    threading.Thread(target=_advice_worker, args=(ev,),
                     name="oktimas-advice", daemon=True).start()


def _advice_worker(ev):
    now = time.time()
    if now - _last_advice[0] < _ADVICE_GAP:
        return
    _last_advice[0] = now
    try:
        from brain.universal_llm import universal_llm
        prompt = (
            "Tum OKTIMAS ke proactive watchman ke assistant ho. Yeh system event aaya:\n"
            f"  kind: {ev['kind']}\n  detail: {ev['message']}\n"
            f"  current prescription: {ev.get('action', 'warn')}\n"
            "2 line me Roman Urdu me batao: (1) kitna serious hai, (2) Hassan ke liye "
            "ek concrete immediate step. Sirf jawab, koi intro nahi.")
        advice = universal_llm.ask(prompt)
        if advice:
            ev["advice"] = str(advice)[:400]
            try:
                print(f"\n[Proactive] 🧠 advice: {ev['advice']}")
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _hit(key, need):
    _hits[key] = _hits.get(key, 0) + 1
    return _hits[key] >= need


def _clear(key):
    _hits.pop(key, 0)


# ============================================================
# MONITORS — har ek try/except wrapped, kabhi crash nahi
# ============================================================
def _m_ram():
    r = psutil.virtual_memory()
    if r.percent > 92:
        if _hit("ram", 2):
            top = _top_mem_procs(3)
            _log_event("ram_pressure",
                       f"RAM {r.percent:.0f}% full — top: {top}",
                       "prescription: 'system doctor' ya 'system kill <pid>'")
            _safe_ram_relief()
            _clear("ram")
    else:
        _clear("ram")


def _safe_ram_relief():
    """Sirf Windows idle-task flush — reversible, destructive nahi."""
    try:
        subprocess.run(["rundll32.exe", "advapi32.dll,ProcessIdleTasks"],
                       timeout=20, capture_output=True)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _m_disk():
    d = psutil.disk_usage("C:\\")
    free_pct = 100 - d.percent
    if free_pct < 8:
        if _hit("disk", 2):
            _log_event("disk_low", f"C: sirf {free_pct:.1f}% free",
                       "prescription: 'system diskbig' — bari files dekho")
            _clear("disk")
    else:
        _clear("disk")


def _m_cpu():
    cpu = psutil.cpu_percent(interval=0.3)
    if cpu > 95:
        if _hit("cpu", 3):  # ~3 consecutive sweeps
            tops = sorted(
                psutil.process_iter(["pid", "name", "cpu_percent"]),
                key=lambda p: p.info["cpu_percent"] or 0, reverse=True)[:2]
            names = ", ".join(f"{p.info['name']}({p.info['pid']})"
                              for p in tops if p.info["name"])
            _log_event("cpu_sustained", f"CPU {cpu:.0f}% sustained — {names}",
                       "prescription: runaway ho to 'system kill <pid>'")
            _clear("cpu")
    else:
        _clear("cpu")


def _m_battery():
    try:
        b = psutil.sensors_battery()
        if b and not b.power_plugged and b.percent < 15:
            if _hit("batt", 1):
                _log_event("battery_critical", f"Battery {b.percent:.0f}% — charger lagao")
                _clear("batt")
        else:
            _clear("batt")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _m_backend_stuck():
    try:
        from brain import backend_agent
        mgr = getattr(backend_agent, "_manager", None) or getattr(
            backend_agent, "agent_manager", None)
        if mgr is None:
            try:
                mgr = backend_agent.AgentManager.instance()
            except Exception as _e:
                return
        tasks = getattr(mgr, "tasks", {}) or {}
        now = time.time()
        for tid, task in tasks.items():
            st = getattr(task, "status", "")
            hb = getattr(task, "last_heartbeat", 0) or getattr(task, "heartbeat", 0) or 0
            created = getattr(task, "created_at", now) or now
            age_min = (now - created) / 60
            stale_min = (now - hb) / 60 if hb else age_min
            if st == "running" and age_min > 30 and stale_min > 10:
                if _hit(f"stuck_{tid}", 1):
                    _log_event("backend_stuck",
                               f"task {str(tid)[:8]} running {age_min:.0f}min, "
                               f"heartbeat {stale_min:.0f}min purana",
                               "prescription: 'backend status' dekho, zaroorat ho to 'backend stop'")
                    _clear(f"stuck_{tid}")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _m_ports():
    ok_ports = {8765, 8766}
    try:
        owners = {}
        for c in psutil.net_connections(kind="inet"):
            if c.status == psutil.CONN_LISTEN and c.laddr and c.laddr.port in ok_ports and c.pid:
                try:
                    pname = psutil.Process(c.pid).name().lower()
                except Exception as _e:
                    pname = "?"
                owners[c.laddr.port] = (c.pid, pname)
        for port, (pid, pname) in owners.items():
            # OKTIMAS khud python se chalta hai — python.exe normal hai
            if pname and "python" not in pname:
                if _hit(f"port_{port}", 2):
                    _log_event("port_conflict",
                               f"port {port} par {pname} (pid {pid}) baitha hai — "
                               f"OKTIMAS dashboard/API nahi chal sakta",
                               "prescription: 'system kill_port {port}' (agar OKTIMAS chalana hai)")
                    _clear(f"port_{port}")
            else:
                _clear(f"port_{port}")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _m_zombies():
    try:
        zombies = []
        for p in psutil.process_iter(["ppid", "name", "create_time"]):
            try:
                if p.info["name"] and "python" in p.info["name"].lower():
                    ppid = p.info["ppid"]
                    if ppid and ppid > 0:
                        try:
                            psutil.Process(ppid)
                        except psutil.NoSuchProcess:
                            age_min = (time.time() - p.info["create_time"]) / 60
                            if age_min > 10:
                                zombies.append((p.pid, age_min))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        if len(zombies) >= 2:
            if _hit("zombie", 1):
                desc = ", ".join(f"pid {pid} ({age:.0f}min)" for pid, age in zombies[:4])
                _log_event("zombie_python", f"{len(zombies)} orphan python processes — {desc}",
                           "prescription: 'system kill <pid>' (OKTIMAS main.py protected hai)")
                _clear("zombie")
        else:
            _clear("zombie")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _m_onedrive():
    """OneDrive down = OKTIMAS project files sync risk (brain/ OneDrive me hai)."""
    try:
        alive = any("onedrive" in (p.info["name"] or "").lower()
                    for p in psutil.process_iter(["name"]))
        if not alive:
            if _hit("onedrive", 3):  # ~6 min tak down
                _log_event("onedrive_down",
                           "OneDrive.exe nahi chal raha — brain/ files sync nahi hongi",
                           "prescription: OneDrive manually start karo")
                _clear("onedrive")
        else:
            _clear("onedrive")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _wellbeing_nudge_due():
    now = time.time()
    if now - _last_nudge[0] < _WELLBEING_GAP:
        return False
    _last_nudge[0] = now
    return True


def _m_wellbeing():
    """Biometric snapshots se wellbeing nudge — camera KHUD NAHI kholta,
    sirf mood_check() ki recorded numbers padhta hai (privacy: no images)."""
    try:
        if not os.path.exists(_WELLBEING_FILE):
            return
        with open(_WELLBEING_FILE, "r", encoding="utf-8") as f:
            snap = json.load(f)
        if not isinstance(snap, dict) or "ts" not in snap:
            return
        try:
            from datetime import datetime
            age_min = (datetime.now() - datetime.strptime(
                snap["ts"], "%Y-%m-%d %H:%M:%S")).total_seconds() / 60
        except Exception as _e:
            return
        if age_min > 30:
            return  # purana data — user ab shayad saamne hi nahi
        stressed = snap.get("stress") == "high"
        mood = str(snap.get("mood", "")).lower()
        low_mood = any(w in mood for w in
                       ("sad", "tired", "upset", "angry", "thaka", "down"))
        if (stressed or low_mood) and _wellbeing_nudge_due():
            bits = []
            if stressed:
                bits.append("stress signals (head movement tez)")
            if low_mood:
                bits.append(f"mood '{snap.get('mood')}'")
            _log_event("wellbeing_nudge",
                       " + ".join(bits) + " — 2-min break lo, paani piyo, deep breathing",
                       "warn")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


# ---- v1.1 CALENDAR BRIDGE (blueprint: scheduled_time producer) ----
_CAL_FIRED = set()      # event ids jo event 'scheduled_time' dispatch ho chuke
_CAL_FILE_SWAP = {}     # golden/test sandboxes: {"upcoming": callable ka result}


def _m_calendar():
    """Calendar monitor — due events (<=15 min) ko automation JSON rules
    tak pahonchata hai (scheduled_time listeners fire karke actions chalate
    hain). Calendar KHUD nahi chalata — sirf bridge + event log (safe)."""
    try:
        if _CAL_FILE_SWAP:
            evs = list(_CAL_FILE_SWAP.get("upcoming", []))
        else:
            from brain import calendar_engine
            evs = calendar_engine.upcoming_within(1)   # 1 hour window
        for e in evs:
            eid = str(e.get("id", e.get("date", "") + e.get("time", "")))
            if eid in _CAL_FIRED:
                continue
            title, ttime = str(e.get("title", "?")), str(e.get("time", "?"))
            try:
                from datetime import datetime as _dt
                d = _dt.strptime(e.get("date", "") + " " + ttime,
                                 "%Y-%m-%d %H:%M")
                mins = (d - _dt.now()).total_seconds() / 60
                if mins > 15:
                    continue  # abhi door hai
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            _CAL_FIRED.add(eid)
            _log_event("calendar_due",
                       f"📅 '{title}' @ {ttime} — calendar event due",
                       "info")
            try:
                from brain.skill_packs.automation import dispatch
                dispatch("scheduled_time", {"id": eid, "title": title,
                                            "time": ttime,
                                            "date": e.get("date", "")})
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _m_email_watch():
    """EMAIL WATCH (v1.0) — sirf Hassan ON kare to net hota hai.
    OFF default: sweep() khali '' return karta hai (cheap). ON par
    imap READ-ONLY (BODY.PEEK) + keyword filter + automation rules."""
    try:
        from tools import email_watch
        st = email_watch._load_state()
        if not st.get("on"):
            return
        msg = email_watch.sweep()
        # sirf jab naye matched emails fire hui ho (empty sweeps quiet)
        if msg and "\n  • " in msg:
            _log_event("email_watch", msg[:280], "info")
    except Exception as e:
        _sf_log(__file__, 0, e)


_MONITORS = [_m_ram, _m_disk, _m_cpu, _m_battery, _m_backend_stuck,
             _m_ports, _m_zombies, _m_onedrive, _m_wellbeing, _m_calendar,
             _m_email_watch]


def _top_mem_procs(n=3):
    procs = []
    for p in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            if p.info["memory_info"]:
                procs.append((p.info["memory_info"].rss, p.info["pid"], p.info["name"]))
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    procs.sort(reverse=True)
    return ", ".join(f"{name}({pid}, {m // 1048576}MB)" for m, pid, name in procs[:n])


# ============================================================
# SWEEP LOOP (daemon thread)
# ============================================================
def _sweep_loop():
    while STATE["running"]:
        for m in _MONITORS:
            try:
                m()
            except Exception as _e:
                pass  # watchman khud kabhi gir nahi sakta
        STATE["checks_done"] += 1
        # sleep in small steps so stop() is responsive
        for _ in range(STATE["interval"]):
            if not STATE["running"]:
                break
            time.sleep(1)


def start(interval=120):
    """Watchman shuru karo (daemon thread)."""
    interval = max(30, min(int(interval), 3600))
    if STATE["running"]:
        return f"ℹ️ Proactive already chal raha hai ({STATE['interval']}s interval) — pehle 'proactive stop' karo interval badalne ke liye"
    STATE["interval"] = interval
    STATE["running"] = True
    STATE["started_at"] = time.strftime("%H:%M:%S")
    STATE["thread"] = threading.Thread(target=_sweep_loop,
                                       name="oktimas-proactive", daemon=True)
    STATE["thread"].start()
    return (f"🛡️ PROACTIVE WATCHMAN ON — har {interval}s mein {len(_MONITORS)} monitors. "
            f"Kabhi destructive nahi (ORDER-GATE): warn + prescribe.")


def stop():
    if not STATE["running"]:
        return "ℹ️ Proactive watchman pehle se band hai."
    STATE["running"] = False
    t = STATE.get("thread")
    if t and t.is_alive():
        t.join(timeout=5)
    STATE["thread"] = None
    return "🛑 Proactive watchman band."


def status():
    on = STATE["running"]
    since = STATE.get("started_at") or "—"
    lines = ["🛡️ PROACTIVE AGENCY — status", "─" * 46,
             f"  Watchman : {'✅ ON (har ' + str(STATE['interval']) + 's)' if on else '❌ OFF'}",
             f"  Since    : {since}",
             f"  Sweeps   : {STATE['checks_done']} ({len(_MONITORS)} monitors each)",
             f"  Events   : {len(STATE['events'])} recorded",
             "─" * 46,
             "  Monitors: ram_pressure | disk_low | cpu_sustained | battery_critical |",
             "            backend_stuck | port_conflict | zombie_python | onedrive_sync |",
             "            wellbeing_nudge",
             "  Auto-fix policy: sirf safe/reversible (idle-flush, DNS). Baqi prescribe."]
    return "\n".join(lines)


def events(n=10):
    if not STATE["events"]:
        return "📭 PROACTIVE EVENTS: koi nahi — sab theek chal raha hai. (watchman on ho to events yahan aayenge)"
    lines = [f"⚡ PROACTIVE EVENTS — last {min(n, len(STATE['events']))}:", "─" * 46]
    for e in STATE["events"][-n:][::-1]:
        lines.append(f"  [{e['ts']}] {e['kind']}: {e['message']}")
        if e.get("action") and e["action"] != "warn":
            lines.append(f"      → {e['action']}")
        if e.get("advice"):
            lines.append(f"      🧠 {e['advice']}")
    return "\n".join(lines)


def run_once():
    """Abhi ek sweep chalao (testing/debug)."""
    fired = 0
    for m in _MONITORS:
        before = len(STATE["events"])
        try:
            m()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        fired += len(STATE["events"]) - before
    STATE["checks_done"] += 1
    return f"✅ Manual sweep complete — {fired} event(s). 'proactive events' dekho."


# ============================================================
# DAILY BRIEFING (Phase C)
# ============================================================
def briefing():
    """Aaj ki briefing — SEHAT + DIL + KAAM + WATCHMAN, ek jagah.
    Optional LLM se EK motivating mashwara (failure par section skip)."""
    now = time.time()
    if now - _last_briefing[0] < _BRIEFING_GAP:
        wait = int(_BRIEFING_GAP - (now - _last_briefing[0]))
        return (f"ℹ️ Briefing abhi ban chuki hai — {wait}s baad dobara "
                f"'proactive briefing' likho (cooldown {_BRIEFING_GAP}s).")
    _last_briefing[0] = now

    lines = ["📋 OKTIMAS DAILY BRIEFING — " +
             time.strftime("%d %b %Y, %H:%M"), "─" * 46]

    try:
        vm = psutil.virtual_memory()
        du = psutil.disk_usage("C:\\")
        bat = psutil.sensors_battery()
        bline = (f"{bat.percent:.0f}%{' ⚡charging' if bat.power_plugged else ' 🔋on-battery'}"
                 if bat else "no-battery")
        lines.append(f"  SEHAT   : RAM {vm.percent:.0f}% | C: {100 - du.percent:.0f}% free | {bline}")
    except Exception as _e:
        lines.append("  SEHAT   : (na mil saka)")

    try:
        if os.path.exists(_WELLBEING_FILE):
            with open(_WELLBEING_FILE, "r", encoding="utf-8") as f:
                snap = json.load(f)
            lines.append(f"  DIL     : mood '{snap.get('mood', '?')}' "
                         f"({snap.get('stress', '?')} stress, {snap.get('bpm', 0)} BPM) — {snap.get('ts', '?')}")
        else:
            lines.append("  DIL     : biometric check nahi hua abhi ('mood check' chalao)")
    except Exception as _e:
        lines.append("  DIL     : (na mil saka)")

    try:
        from brain import backend_agent
        mgr = getattr(backend_agent, "_manager", None) or getattr(
            backend_agent, "agent_manager", None)
        if mgr is None:
            try:
                mgr = backend_agent.AgentManager.instance()
            except Exception as _e:
                mgr = None
        tasks = getattr(mgr, "tasks", {}) if mgr else {}
        run = sum(1 for t in tasks.values() if getattr(t, "status", "") == "running")
        done = sum(1 for t in tasks.values()
                   if getattr(t, "status", "") in ("done", "completed"))
        lines.append(f"  KAAM    : {len(tasks)} tasks ({run} running, {done} done)")
    except Exception as _e:
        lines.append("  KAAM    : (na mil saka)")

    if STATE["events"]:
        kinds = {}
        for e in STATE["events"]:
            kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
        top = ", ".join(f"{k}×{v}" for k, v in
                        sorted(kinds.items(), key=lambda x: -x[1])[:4])
        lines.append(f"  WATCHMAN: {len(STATE['events'])} events — {top}")
        for e in STATE["events"][-3:][::-1]:
            lines.append(f"      • [{e['ts']}] {e['kind']}: {e['message'][:70]}")
    else:
        lines.append("  WATCHMAN: sab calm — koi event nahi")

    try:
        from brain.universal_llm import universal_llm
        ctx = "\n".join(lines[2:9])
        tip = universal_llm.ask(
            "Tum OKTIMAS ho. Aaj ki yeh situation hai:\n" + ctx +
            "\nRoman Urdu me EK line me aaj ka mashwara do (motivating, practical). Sirf line.")
        if tip:
            lines += ["─" * 46, "🌟 AAJ KA MASHWARA: " + str(tip)[:220]]
    except Exception as _e:
        _sf_log(__file__, 0, _e)

    return "\n".join(lines)


# ============================================================
# v1.1 MORNING BRIEFING SCHEDULER (subah fixed time automatic)
# ============================================================
_BRIEF_CFG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "proactive_brief.json")
_BRIEF_CHECK_GAP = 20  # scheduler loop tick (s)


def _brief_cfg():
    """briefing config read (file) — {'on': bool, 'time': 'HH:MM',
    'fired': 'YYYY-MM-DD'}"""
    try:
        with open(_BRIEF_CFG_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return d
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"on": False, "time": "09:00", "fired": ""}


def _brief_save(cfg):
    try:
        with open(_BRIEF_CFG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=1)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _brief_due(cfg=None, now=None):
    """Pure decision (offline-testable): aaj briefing fire karni hai?

    Rules: scheduler ON + time:HH:MM match THA aaj + is date pe fire
    pehle nahi hui. now = (date_str, hhmm) tuple test ke liye inject hota.
    """
    cfg = cfg or _brief_cfg()
    if not cfg.get("on"):
        return False
    hhmm = time.strftime("%H:%M") if now is None else now[1]
    today = time.strftime("%Y-%m-%d") if now is None else now[0]
    sched = str(cfg.get("time", "09:00")).strip() or "09:00"
    if hhmm < sched:              # aaj ka time abhi aaya hi nahi
        return False
    return cfg.get("fired", "") != today


def briefing_set(mode=""):
    """'proactive schedule on' / 'off' / '09:00' / khali → status."""
    cfg = _brief_cfg()
    m = str(mode or "").strip().lower()
    if m in ("", "status", "haal"):
        return (f"⏰ BRIEFING SCHEDULER: {'ON ✅' if cfg.get('on') else 'OFF'}"
                f" — daily {cfg.get('time', '09:00')} | aaj fire: "
                f"{'HO GAYA ✅' if cfg.get('fired') == time.strftime('%Y-%m-%d') else 'awaiting'}"
                f"\n   badlo: 'proactive schedule on' | 'off' | '07:30' jaisa")
    if m in ("on", "start", "enable"):
        cfg["on"] = True
        _ensure_brief_loop()
        _brief_save(cfg)
        return (f"⏰ SUBAH BRIEFING ON — roz {cfg.get('time', '09:00')} par "
                f"briefing khud banegi")
    if m in ("off", "stop", "disable"):
        cfg["on"] = False
        _brief_save(cfg)
        return "⏰ SUBAH BRIEFING OFF — sirf 'proactive briefing' likhne par"
    # time set, jaise '09:00' ya '7:30'
    import re as _re
    if _re.fullmatch(r"([01]?\d|2[0-3]):[0-5]\d", m):
        hh, mm = m.split(":")
        cfg["time"] = f"{int(hh):02d}:{mm}"
        cfg["fired"] = ""        # naya time aaj hi take effect kare
        _brief_save(cfg)
        return (f"⏰ Briefing time set: DAILY {cfg['time']}"
                f"{' — scheduler ON ✅' if cfg.get('on') else ' (scheduler OFF — on karo)'}")
    return ("❌ Format: proactive schedule on | off | status | 09:00")


def _brief_loop():
    """Scheduler daemon: har 20s check — due ho to briefing fire (ek/din)."""
    while True:
        try:
            cfg = _brief_cfg()
            if cfg.get("on") and _brief_due(cfg):
                try:
                    txt = briefing()
                except Exception as _e:
                    txt = f"briefing fail: {_e}"
                    _sf_log(__file__, 0, _e)
                cfg["fired"] = time.strftime("%Y-%m-%d")
                _brief_save(cfg)
                first = " | ".join(ln.strip() for ln in txt.splitlines()[:6])
                _log_event("morning_briefing", first[:280], "info")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        for _i in range(_BRIEF_CHECK_GAP):
            time.sleep(1)


_brief_thread = [None]


def _ensure_brief_loop():
    if _brief_thread[0] is None or not _brief_thread[0].is_alive():
        th = threading.Thread(target=_brief_loop, daemon=True,
                              name="BriefScheduler")
        _brief_thread[0] = th
        th.start()


# startup: agar config ON hai to scheduler shuru (import par hi)
try:
    if _brief_cfg().get("on"):
        _ensure_brief_loop()
except Exception as _e:
    _sf_log(__file__, 0, _e)


# ============================================================
# ROUTER
# ============================================================
def proactive_command(text=""):
    t = (text or "").strip().lower()
    parts = t.split()
    if not t or parts[0] == "status":
        return status()
    if parts[0] in ("start", "on", "run"):
        iv = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 120
        return start(iv)
    if parts[0] in ("stop", "off"):
        return stop()
    if parts[0] in ("events", "log", "history"):
        n = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 10
        return events(n)
    if parts[0] in ("sweep", "check", "now"):
        return run_once()
    if parts[0] in ("briefing", "daily"):
        return briefing()
    if parts[0] in ("schedule", "scheduler"):
        mode = parts[1] if len(parts) > 1 else ""
        return briefing_set(" ".join(parts[1:]))
    if parts[0] in ("emailwatch", "email-watch", "email_watch"):
        try:
            from tools import email_watch
            return email_watch.command(" ".join(parts[1:]))
        except Exception as e:
            return f"❌ email watch router fail: {str(e)[:100]}"
    return ("❌ Commands: 'proactive status' | 'proactive start' [interval_s] | "
            "'proactive stop' | 'proactive events' [n] | 'proactive sweep' | "
            "'proactive briefing' | 'proactive schedule on|off|09:00' | "
            "'proactive emailwatch on|off|status [kw,kw]'")
