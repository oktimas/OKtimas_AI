"""
OKTIMAS BACKEND AGENT SYSTEM v1.0 — PARALLEL MULTI-AGENT ORCHESTRATOR
======================================================================
Backend execution engine — "world-class se ziyada":

  - UNLIMITED CONCURRENT AGENTS (default — har queued task foran apna agent
    thread payta hai; chaaho to max_workers number se cap lagao. I/O-bound
    LLM/file/network tasks threads par perfectly scale karte hain; OS thread
    limit touch hone par scheduler queue hold karke retry karta hai)
  - LONG-RUNNING TASKS: har step ke baad CHECKPOINT (crash-safe), HEARTBEAT,
    WATCHDOG (hung agent detection), restart par RESUME from checkpoint
  - FULL AGENTIC LOOP per agent: PLAN -> EXECUTE -> VERIFY -> ADAPT
    (step fail ho to feedback ke saath doosra raasta try karta hai)
  - SUB-AGENT SWARM: agent khud subtasks spawn kar sakta hai (parent-child tree)
  - PRIORITY SCHEDULING: zyada important kaam pehle
  - GUI RESOURCE LOCK: parallel agents ek hi PC share karte hain — GUI tools
    (click/type/screenshot) ek waqt mein sirf ek agent use karta hai,
    background tools (file/command/web) sab parallel
  - DASHBOARD REST API (port 8765): GET /status /tasks /health,
    POST /submit /stop /stop_all — future dashboard directly plug ho jayegi
  - LLM-DEAD FALLBACK: deterministic tasks (direct tool JSON) bina LLM ke chalte
    hain — GEMINI dead ho tab bhi backend zinda
  - STOP SYSTEM integrated
"""
import os
import json
import inspect
import re
import shlex
import time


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

import uuid
import threading
import subprocess
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TASKS_FILE = os.path.join("brain", "backend_tasks.json")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# GUI-exclusive tools — ek hi agent ek waqt mein PC control kare
GUI_PREFIXES = ("click", "type_", "press", "scroll", "open_", "new_tab", "close_tab",
                "switch_window", "minimize", "mouse", "smart_", "cu_", "screenshot",
                "copy", "paste", "save", "youtube_play", "youtube_pause")
SAFE_COMMAND = re.compile(
    r"""^(?:python|py)\s+-m\s+(?:py_compile|unittest)"""
    r"""(?:\s+(?:"[^"\r\n]*"|'[^'\r\n]*'|[A-Za-z0-9_.:/\\-]+))*$""",
    re.IGNORECASE,
)
SENSITIVE_NAMES = {
    ".env", "firebase_key.json", "id_rsa", "id_ed25519",
}


def _resolve_backend_path(path):
    if not isinstance(path, str) or not path.strip():
        raise ValueError("Path must be a non-empty string")
    root = os.path.realpath(ROOT)
    resolved = os.path.realpath(
        path if os.path.isabs(path) else os.path.join(root, path)
    )
    try:
        within_root = os.path.commonpath((root, resolved)) == root
    except ValueError as exc:
        raise ValueError("Path must stay inside the project directory") from exc
    if not within_root:
        raise ValueError("Path must stay inside the project directory")

    relative = os.path.relpath(resolved, root)
    for part in relative.split(os.sep):
        lowered = part.lower()
        if (
            lowered in SENSITIVE_NAMES
            or lowered.startswith(".env.")
            or lowered.endswith((".db", ".db-wal", ".db-shm", ".sqlite", ".sqlite3",
                                 ".pem", ".p12", ".key"))
            or lowered == ".ssh"
        ):
            raise ValueError("Access to sensitive project files is not allowed")
    return resolved


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _atomic_save(path, data):
    """OneDrive-safe write: temp file + atomic replace (partial JSON kabhi nahi)"""
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _load(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return default


# ============================================================
# BACKEND-NATIVE TOOLS — hamesha available, LLM ki zaroorat nahi
# ============================================================
def be_file_write(path="", content=""):
    full = _resolve_backend_path(path)
    os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(str(content))
    return f"✅ File likhi: {path} ({len(str(content))} chars)"


def be_file_read(path=""):
    full = _resolve_backend_path(path)
    with open(full, "r", encoding="utf-8", errors="replace") as f:
        return f.read()[:4000]


def be_file_list(path="."):
    full = _resolve_backend_path(path)
    items = []
    for name in sorted(os.listdir(full)):
        try:
            _resolve_backend_path(os.path.join(full, name))
        except ValueError:
            continue
        items.append(name)
        if len(items) >= 100:
            break
    return "\n".join(items)


def be_run_command(cmd=""):
    if not isinstance(cmd, str) or not SAFE_COMMAND.fullmatch(cmd.strip()):
        raise ValueError(
            "Only `python -m py_compile ...` and `python -m unittest ...` "
            "commands are allowed; shell commands are disabled"
        )
    argv = shlex.split(cmd, posix=False)
    argv = [
        arg[1:-1] if len(arg) >= 2 and arg[0] == arg[-1] and arg[0] in "\"'"
        else arg
        for arg in argv
    ]
    r = subprocess.run(argv, shell=False, capture_output=True, text=True,
                       timeout=120, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    return f"exit={r.returncode}\n{out[:3000]}"


def be_wait(seconds=2):
    time.sleep(min(float(seconds), 60))
    return f"✅ {seconds}s wait complete"


def be_web_fetch(url=""):
    req = urllib.request.Request(url, headers={"User-Agent": "OKtimas/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")[:4000]


BE_TOOLS = {
    "be_file_write": {"func": be_file_write, "desc": "File likhna (path, content)", "params": ["path", "content"]},
    "be_file_read": {"func": be_file_read, "desc": "File padhna (path)", "params": ["path"]},
    "be_file_list": {"func": be_file_list, "desc": "Folder listing (path)", "params": ["path"]},
    "be_run_command": {"func": be_run_command, "desc": "Run Python compile/tests only; shell disabled (cmd)", "params": ["cmd"]},
    "be_wait": {"func": be_wait, "desc": "Seconds wait karna", "params": ["seconds"]},
    "be_web_fetch": {"func": be_web_fetch, "desc": "URL ka content lena (url)", "params": ["url"]},
}


# ============================================================
# BACKEND AGENT — ek worker (thread), ek task
# ============================================================
class BackendAgent(threading.Thread):
    def __init__(self, manager, task):
        super().__init__(daemon=True, name=f"BA-{task['id'][:8]}")
        self.manager = manager
        self.task = task

    def _beat(self):
        self.task["heartbeat"] = time.time()
        self.manager.save()

    def _stopped(self):
        try:
            from brain.stop_manager import stop_manager
            if stop_manager.is_stopped():
                return True
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return self.task.get("_stop_flag")

    def run(self):
        t = self.task
        t["status"] = "running"
        t["started_at"] = _now()
        self._beat()
        print(f"[BA] 🚀 Agent start: {t['id'][:8]} — {t['title'][:60]}")

        result = self._execute(t)
        # Watchdog race guard: task doosri jagah requeue ho chuka ho to overwrite na karo
        if self.manager.tasks.get(t["id"], {}).get("status") != "running":
            return
        t = self.manager.tasks[t["id"]]
        if result["ok"]:
            t["status"] = "done"
            t["result"] = result["answer"]
        elif result["stopped"]:
            t["status"] = "stopped"
            t["result"] = result["answer"]
        else:
            t["status"] = "failed"
            t["error"] = result["answer"]
        t["finished_at"] = _now()
        t["duration"] = round(time.time() - t.get("_t_start", time.time()), 1)
        self.manager.save(force=True)
        print(f"[BA] {'✅' if result['ok'] else '❌'} Agent finish: {t['id'][:8]} [{t['status']}]")
        self.manager.on_agent_exit(t["id"])

    # ---------------- AGENTIC LOOP ----------------
    def _execute(self, t):
        # Direct mode first — prompt explicit tool-JSON ho to LLM skip (deterministic)
        direct = self._direct_exec(t)
        if direct is not None:
            return direct

        max_steps = t.get("max_steps", 25)
        timeout = t.get("timeout", 1800)
        t["_t_start"] = time.time()

        for step in range(len(t["steps"]), max_steps):
            if self._stopped():
                return {"ok": False, "stopped": True, "answer": "STOP signal — checkpoint saved"}
            if time.time() - t["_t_start"] > timeout:
                return {"ok": False, "stopped": False, "answer": f"Timeout {timeout}s — checkpoint saved"}

            self._beat()
            decision = self._plan(t)
            if decision is None:
                return {"ok": False, "stopped": False,
                        "answer": "LLM sab providers fail — task checkpoint par saved. "
                                  "Direct mode: {'tool': name, 'args': {...}} JSON prompt se bina LLM chal sakta hai."}

            action = str(decision.get("action", "")).strip()
            args = decision.get("args") or {}
            thought = str(decision.get("thought", ""))[:300]

            # FINISH — task complete
            if action in ("finish", "done", "complete"):
                t["steps"].append({"n": step + 1, "thought": thought,
                                   "action": "finish", "ok": True,
                                   "observation": ""})
                self.manager.save()
                return {"ok": True, "stopped": False,
                        "answer": str(decision.get("final_answer", thought))[:2000]}

            # SPAWN — sub-agent (swarm)
            if action in ("spawn_subtask", "spawn"):
                sub_prompt = args.get("prompt", "")
                if sub_prompt:
                    sub_id = self.manager.submit_task(
                        sub_prompt, title=f"sub:{t['id'][:6]}",
                        priority=t.get("priority", 0), parent_id=t["id"])
                    obs = f"Sub-agent spawn hua: {sub_id[:8]} (background mein chalega)"
                else:
                    obs = "❌ spawn ke liye 'prompt' arg chahiye"

            # TOOL execute
            else:
                obs = self._exec_tool(action, args)

            entry = {"n": step + 1, "thought": thought, "action": action,
                     "ok": not str(obs).startswith("❌"),
                     "observation": str(obs)[:600]}
            t["steps"].append(entry)
            self._beat()
            print(f"[BA]   step {step + 1}/{max_steps} {action} → {str(obs)[:80]}")

        return {"ok": False, "stopped": False,
                "answer": f"Max steps ({max_steps}) complete — checkpoint saved, "
                          f"task resume ho kar aage chal sakta hai"}

    # ---------------- PLAN (LLM) ----------------
    def _plan(self, t):
        try:
            from brain.universal_llm import UniversalLLM
        except Exception as _e:
            return None
        tools_desc = self.manager.tools_description()
        history = ""
        for s in t["steps"][-6:]:
            history += (f"- [{s['n']}] {s['action']} → "
                        f"{'OK' if s.get('ok') else 'FAIL'}: {s.get('observation', '')[:200]}\n")
        last_fail = ""
        if t["steps"] and not t["steps"][-1].get("ok"):
            last_fail = f"\nLAST ERROR (doosra raasta try karo): {t['steps'][-1].get('observation', '')[:300]}"

        constitution = ""
        try:
            from brain.oktimas_constitution import get_core_rules
            constitution = get_core_rules()
        except Exception as _e:
            _sf_log(__file__, 0, _e)

        prompt = f"""You are OKTIMAS Backend Agent — autonomous task executor.
CURRENT DATETIME: {datetime.now().strftime('%Y-%m-%d %H:%M %A')}
TASK: {t['prompt']}

{constitution}

COMPLETED STEPS:
{history or '(none yet)'}{last_fail}

AVAILABLE TOOLS:
{tools_desc}

SPECIAL ACTIONS: "finish" (task complete — final_answer do), "spawn_subtask" (args: {{"prompt": "..."}} — parallel sub-agent).
RULES:
- Tum khud OKTIMAS ho — full power, koi excuse nahi. Output professional + Roman Urdu.
- Har step ek hi action. Tool fail ho to agli baar different approach.
- Missing info pehle authorized tools se khud dhoondo (be_run_command, be_web_fetch, be_file_read); material ambiguity ya approval ki zaroorat ho to focused sawal poochho.
- Kaam COMPLETE hone par hi "finish" use karo — adhoora kaam finish = fail.
- Result VERIFY karo (file bani? code chala? data sahi?) — phir hi finish.
- Agar observation 🔒 (autonomy-blocked) ya ⏳ (approval pending) aaye to RETRY mat karo — us step ko skip karke alternative raasta dhoondo ya user ko bata ke finish karo.
Return ONLY JSON: {{"thought": "...", "action": "tool_name", "args": {{...}}}}
Ya complete hone par: {{"thought": "...", "action": "finish", "final_answer": "..."}}"""
        for attempt in range(3):
            try:
                self._beat()
                resp = UniversalLLM().ask(prompt, json_mode=True)
            except Exception as _e:
                resp = None
            if isinstance(resp, dict):
                return resp
            if isinstance(resp, str):
                try:
                    s, e = resp.find("{"), resp.rfind("}") + 1
                    return json.loads(resp[s:e])
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
            if attempt < 2:
                print(f"[BA]   LLM attempt {attempt + 1} fail — 4s backoff (transient)")
                time.sleep(4)  # free-tier rate limit — backoff aur retry
        return None

    # ---------------- EXECUTE TOOL ----------------
    def _exec_tool(self, name, args):
        all_tools = dict(BE_TOOLS)
        try:
            from brain.tool_registry import TOOLS
            all_tools.update(TOOLS)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        if name not in all_tools:
            return f"❌ Tool '{name}' nahi mila — available: {', '.join(list(all_tools)[:15])}..."
        if not isinstance(args, dict):
            return "❌ Tool arguments must be an object"
        spec = all_tools[name]
        params = spec.get("params", [])
        if any(not isinstance(param, str) for param in args):
            return "❌ Tool argument names must be strings"
        unexpected = sorted(set(args) - set(params))
        if unexpected:
            return f"❌ Unexpected args for {name}: {unexpected} (allowed: {params})"
        clean = dict(args)
        # ---------- AUTONOMY LADDER GATE (#58) ----------
        try:
            from brain.tool_certificates import check_action, queue_approval
            _cert = check_action(name, clean, context="backend")
        except Exception as _e:
            _cert = None
        if _cert:
            if _cert["decision"] == "blocked":
                return (f"🔒 '{name}' blocked — autonomy L{_cert['level']} < "
                        f"required L{_cert['cert']['min_level']} "
                        f"({_cert['cert']['category']} category). "
                        f"Autonomy barhao ya skip karo.")
            if _cert["decision"] == "approval-needed":
                try:
                    _p = queue_approval(name, clean)
                    _pid = _p.get("id")
                except Exception as _e:
                    return f"❌ Approval queue error: {_e}"
                return (f"⏳ '{name}' approval pending #{_pid} — silent execute "
                        f"NAHI hua. User 'safety approve {_pid}' de to chalega; "
                        f"abhi skip karo ya alternative use karo.")
        try:
            inspect.signature(spec["func"]).bind(**clean)
            if any(name.startswith(px) for px in GUI_PREFIXES):
                with self.manager.gui_lock(timeout=120):
                    out = spec["func"](**clean)
            else:
                out = spec["func"](**clean)
            return str(out)[:600] if out is not None else "✅ (no output)"
        except Exception as e:
            return f"❌ {type(e).__name__}: {e}"

    # ---------------- DIRECT MODE (LLM-dead fallback) ----------------
    def _direct_exec(self, t):
        p = t["prompt"].strip()
        try:
            obj = json.loads(p)
            if isinstance(obj, dict) and "tool" in obj:
                obs = self._exec_tool(obj["tool"], obj.get("args", {}))
                t["steps"].append({"n": len(t["steps"]) + 1, "thought": "direct-mode",
                                   "action": obj["tool"], "ok": not str(obs).startswith("❌"),
                                   "observation": str(obs)[:600]})
                self.manager.save()
                ok = not str(obs).startswith("❌")
                return {"ok": ok, "stopped": False, "answer": obs if not ok else obs}
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return None


# ============================================================
# v1.1 PROGRESS TICKER — har 60s live progress stream (dashboard-ready)
# ============================================================
PROGRESS_STREAM_FILE = "brain/progress_stream.jsonl"
PROGRESS_TICK = 60        # seconds between reports (blueprint: 60s)
PROGRESS_KEEP = 200       # file ka rolling cap


def progress_snapshot(tasks=None):
    """Task board ki live photo — dict list (offline-testable pure).

    tasks: AgentManager.tasks jaisa dict {id: task}. Sirf REAL snapshot.
    """
    out = []
    for tid, t in (tasks or {}).items():
        try:
            if str(t.get("status", "")) not in ("running", "queued"):
                continue
            steps = t.get("steps", []) or []
            last = steps[-1] if steps else {}
            out.append({
                "id": tid,
                "status": str(t.get("status", "?")),
                "step": len(steps),
                "max": t.get("max_steps", "?"),
                "title": str(t.get("title", ""))[:60],
                "last": str(last.get("action", "") or last.get(
                    "thought", ""))[:70],
                "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
            })
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return out


def _append_progress(entries):
    """jsonl append — rolling cap. (file IO: test offline ho sakta hai)"""
    try:
        if not entries:
            return 0
        old = []
        try:
            with open(PROGRESS_STREAM_FILE, "r", encoding="utf-8") as f:
                old = f.read().splitlines()
        except FileNotFoundError:
            pass
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        lines = (old + [json.dumps(e, ensure_ascii=False) for e in entries])
        with open(PROGRESS_STREAM_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(lines[-PROGRESS_KEEP:]) + "\n")
        return len(entries)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
        return 0


def _progress_peek(n=6, path=None):
    """Progress stream ki aakhri n entries (dashboard api_live ke liye)."""
    path = path or PROGRESS_STREAM_FILE
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
        out = []
        for ln in lines[-n:]:
            try:
                out.append(json.loads(ln))
            except Exception as _e:
                continue
        return out
    except Exception as _e:
        _sf_log(__file__, 0, _e)
        return []


def _progress_daemon(stop_flag=None):
    """Har 60s: running/queued tasks ka snapshot stream mein likho."""
    while True:
        try:
            mgr = None
            try:
                mgr = AgentManager.instance()
            except Exception as _e:
                mgr = None
            if mgr is not None and getattr(mgr, "tasks", None):
                entries = progress_snapshot(mgr.tasks)
                if entries:
                    _append_progress(entries)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        for _i in range(PROGRESS_TICK):
            time.sleep(1)


# ============================================================
# AGENT MANAGER — orchestrator (unlimited queue + dynamic workers)
# ============================================================
class AgentManager:
    def __init__(self, max_workers=0):
        self.max_workers = max_workers  # 0 = UNLIMITED (default) — cap lagana ho to number do
        self._last_save = 0.0
        self._save_dirty = False
        self.tasks = {}
        self.order = []          # task ids — priority scheduling
        self.agents = {}         # task_id -> BackendAgent (live threads)
        self.gui_lock = threading.Lock()
        self._gui_owner = threading.RLock()
        self.started_at = time.time()
        data = _load(TASKS_FILE, {"tasks": {}})
        self.tasks = data.get("tasks", {})
        self._recover()
        threading.Thread(target=self._scheduler, daemon=True,
                         name="BA-Scheduler").start()
        threading.Thread(target=self._watchdog, daemon=True,
                         name="BA-Watchdog").start()
        threading.Thread(target=_progress_daemon, daemon=True,
                         name="BA-Progress60s").start()
        print(f"[BA] Backend Agent System ready — workers={'UNLIMITED' if not max_workers else max_workers}, "
              f"queue={len([t for t in self.tasks.values() if t['status'] == 'queued'])}")

    # ---------- persistence ----------
    def _recover(self):
        """Restart par: running tasks checkpoint se requeue (steps preserve)"""
        for t in self.tasks.values():
            if t["status"] == "running":
                t["status"] = "queued"
                t["attempts"] = t.get("attempts", 0) + 1
                t["steps"].append({"n": len(t["steps"]) + 1, "thought": "recovered",
                                   "action": "checkpoint-resume", "ok": True,
                                   "observation": "restart ke baad checkpoint se resume"})
        self.order = sorted(
            [tid for tid, t in self.tasks.items() if t["status"] == "queued"],
            key=lambda tid: -self.tasks[tid].get("priority", 0))

    def save(self, force=False):
        # Throttle: unlimited agents har step save karein to disk I/O bottleneck
        # ban jata — max 1 write/sec, watchdog dirty flush karta hai (10s)
        now = time.time()
        if not force and now - self._last_save < 1.0:
            self._save_dirty = True
            return
        self._last_save = now
        self._save_dirty = False
        clean = {}
        for tid, t in self.tasks.items():
            c = {k: v for k, v in t.items() if not str(k).startswith("_")}
            clean[tid] = c
        # done/failed history cap — file kabhi barhti hui na ho
        finished = [tid for tid, t in clean.items() if t["status"] in ("done", "failed")]
        if len(finished) > 500:
            for tid in finished[:-500]:
                del clean[tid]
        _atomic_save(TASKS_FILE, {"tasks": clean})

    FULL_POWER_MODE = os.environ.get("OKTIMAS_FULL_POWER", "1") == "1"
    DEFAULT_MAX_STEPS = 10000 if FULL_POWER_MODE else 25

    # ---------- public API ----------
    def submit_task(self, prompt, title="", priority=0, max_steps=25,
                    timeout=1800, parent_id=None, blocking=False):
        if max_steps is None:
            max_steps = DEFAULT_MAX_STEPS
        tid = uuid.uuid4().hex[:12]
        task = {
            "id": tid, "prompt": str(prompt), "title": title or str(prompt)[:60],
            "status": "queued", "priority": int(priority), "max_steps": int(max_steps),
            "timeout": int(timeout), "parent_id": parent_id,
            "attempts": 0, "steps": [], "result": "", "error": "",
            "created_at": _now(), "heartbeat": time.time(),
        }
        self.tasks[tid] = task
        self.order.insert(0 if priority > 0 else len(self.order), tid)
        if priority > 0:
            self.order.sort(key=lambda x: -self.tasks[x].get("priority", 0))
        self.save(force=True)
        print(f"[BA] 📥 Task submit: {tid[:8]} — {task['title'][:50]}")
        if blocking:
            while self.tasks[tid]["status"] in ("queued", "running"):
                time.sleep(0.3)
            return self.tasks[tid]["result"] or self.tasks[tid]["error"]
        return tid

    def stop_task(self, tid):
        if tid in self.tasks:
            self.tasks[tid]["_stop_flag"] = True
            return f"🛑 Stop signal sent: {tid[:8]}"
        return f"❌ Task {tid[:8]} nahi mila"

    def stop_all(self):
        n = 0
        for t in self.tasks.values():
            if t["status"] in ("queued", "running"):
                t["_stop_flag"] = True
                if t["status"] == "queued":
                    t["status"] = "stopped"
                n += 1
        self.save()
        return f"🛑 {n} tasks stopped"

    def tools_description(self):
        lines = []
        try:
            from brain.tool_registry import TOOLS
            merged = {**BE_TOOLS, **TOOLS}
        except Exception as _e:
            merged = BE_TOOLS
        for name, spec in list(merged.items()):
            params = ", ".join(spec.get("params", []))
            lines.append(f"- {name}({params}): {spec.get('desc', '')}")
        return "\n".join(lines)  # FULL arsenal — har agent OKTIMAS jitna powerful

    def status(self):
        by = {}
        for t in self.tasks.values():
            by[t["status"]] = by.get(t["status"], 0) + 1
        running = [self._brief(t) for t in self.tasks.values() if t["status"] == "running"]
        queued = [self._brief(t) for t in self.tasks.values() if t["status"] == "queued"]
        recent = sorted(self.tasks.values(),
                        key=lambda t: t.get("created_at", ""), reverse=True)[:10]
        return {
            "ok": True, "uptime_s": round(time.time() - self.started_at, 0),
            "max_workers": self.max_workers or "unlimited",
            "counts": by, "running": running, "queued": queued,
            "recent": [self._brief(t) for t in recent],
        }

    def _brief(self, t):
        return {"id": t["id"], "title": t["title"][:60], "status": t["status"],
                "priority": t.get("priority", 0), "steps": len(t.get("steps", [])),
                "max_steps": t.get("max_steps", 25),
                "progress": f"{len(t.get('steps', []))}/{t.get('max_steps', 25)}",
                "heartbeat_age_s": round(time.time() - t.get("heartbeat", time.time()), 0),
                "result": (t.get("result") or t.get("error") or "")[:200]}

    # ---------- scheduler ----------
    def _scheduler(self):
        while True:
            try:
                live = [a for a in self.agents.values() if a.is_alive()]
                while self.order and (not self.max_workers or len(live) < self.max_workers):
                    tid = self.order.pop(0)
                    t = self.tasks.get(tid)
                    if not t or t["status"] != "queued":
                        continue
                    agent = BackendAgent(self, t)
                    try:
                        self.agents[tid] = agent
                        agent.start()
                    except RuntimeError:
                        # OS thread limit poora — task wapas queue, agli cycle retry
                        self.agents.pop(tid, None)
                        self.order.insert(0, tid)
                        print(f"[BA] ⏸ Thread limit — {len(live)} agents chal rahe, baaki queued")
                        break
                    live = [a for a in self.agents.values() if a.is_alive()]
            except Exception as e:
                print(f"[BA] scheduler error: {e}")
            time.sleep(0.5)

    def _watchdog(self):
        while True:
            time.sleep(10)
            try:
                for tid, agent in list(self.agents.items()):
                    t = self.tasks.get(tid)
                    if not t or t["status"] != "running":
                        continue
                    age = time.time() - t.get("heartbeat", time.time())
                    if age > 300:
                        if agent.is_alive():
                            t["_stalled"] = True  # flag only — thread khud recover kar sakta hai
                        else:
                            # thread mari — checkpoint se requeue
                            t["status"] = "queued"
                            t["attempts"] = t.get("attempts", 0) + 1
                            if t["attempts"] > 3:
                                t["status"] = "failed"
                                t["error"] = "Agent 3 baar crash hua"
                            else:
                                self.order.insert(0, tid)
                            self.save(force=True)
            except Exception as e:
                print(f"[BA] watchdog error: {e}")
            # Throttled saves ka dirty flush — kuch bhi pending ho to disk par
            if self._save_dirty:
                try:
                    self.save(force=True)
                except Exception as _e:
                    _sf_log(__file__, 0, _e)

    def on_agent_exit(self, tid):
        self.agents.pop(tid, None)

    # ---------- GUI lock ----------
    def gui_lock(self, timeout=120):
        return _GuiSession(self._gui_owner, timeout)


class _GuiSession:
    """GUI tools ke liye exclusive session — parallel agents PC share karte hain"""
    def __init__(self, lock, timeout):
        self.lock = lock
        self.timeout = timeout
        self.acquired = False

    def __enter__(self):
        self.acquired = self.lock.acquire(timeout=self.timeout)
        if not self.acquired:
            raise TimeoutError("GUI busy — dusra agent PC control mein hai (120s)")
        return self

    def __exit__(self, *a):
        if self.acquired:
            self.lock.release()


agent_manager = AgentManager()


# ============================================================
# DASHBOARD REST API — future dashboard yahan plug hogi
# ============================================================
class _ApiHandler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, {"ok": True, "service": "oktimas-backend-agents"})
        if self.path == "/status":
            return self._send(200, agent_manager.status())
        if self.path == "/tasks":
            return self._send(200, {"tasks": [
                {k: v for k, v in t.items() if not str(k).startswith("_")}
                for t in agent_manager.tasks.values()]})
        self._send(404, {"error": "use /health /status /tasks"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
        except Exception as _e:
            return self._send(400, {"error": "invalid JSON"})
        if self.path == "/submit":
            if not body.get("prompt"):
                return self._send(400, {"error": "prompt required"})
            tid = agent_manager.submit_task(
                body["prompt"], title=body.get("title", ""),
                priority=body.get("priority", 0),
                max_steps=body.get("max_steps", 25),
                timeout=body.get("timeout", 1800))
            return self._send(200, {"task_id": tid, "api": f"GET /tasks"})
        if self.path == "/stop":
            return self._send(200, {"result": agent_manager.stop_task(body.get("task_id", ""))})
        if self.path == "/stop_all":
            return self._send(200, {"result": agent_manager.stop_all()})
        self._send(404, {"error": "use POST /submit /stop /stop_all"})


def start_server(port=8765):
    """Dashboard API server start (idempotent)"""
    if getattr(start_server, "_server", None):
        return f"✅ Already running on port {start_server._port}"
    try:
        srv = ThreadingHTTPServer(("0.0.0.0", port), _ApiHandler)
        start_server._server = srv
        start_server._port = port
        threading.Thread(target=srv.serve_forever, daemon=True,
                         name="BA-ApiServer").start()
        print(f"[BA] 🌐 Dashboard API live: http://localhost:{port}/status")
        return f"✅ Backend API live: http://localhost:{port}/status"
    except OSError as e:
        return f"⚠️ Port {port} busy ({e}) — dusra port try karo"


# ============================================================
# CLI / chat helpers
# ============================================================
def run_backend_command(text):
    """Chat interface: 'backend ...' commands yahan route hote hain"""
    t = text.strip()
    if t.startswith("backend status"):
        s = agent_manager.status()
        return (f"⚙️ Backend Agents — uptime {s['uptime_s']:.0f}s, workers {s['max_workers']}\n"
                f"📊 {json.dumps(s['counts'])}\n"
                f"🏃 Running: {len(s['running'])} | 📥 Queued: {len(s['queued'])}\n"
                + "\n".join(f"  • {r['id'][:8]} [{r['progress']}] {r['title']}"
                            for r in s["running"][:5]))
    if t.startswith("backend server"):
        return start_server(8765)
    if t.startswith("backend stop all"):
        return agent_manager.stop_all()
    if t.startswith("backend stop "):
        return agent_manager.stop_task(t.replace("backend stop ", "").strip())
    if t.startswith("backend task ") or t.startswith("backend "):
        prompt = t.replace("backend task ", "", 1).replace("backend ", "", 1).strip()
        if not prompt:
            return "❌ Kaam likho: 'backend <kaam>' jaise 'backend file banao test.txt'"
        tid = agent_manager.submit_task(prompt, priority=1)
        return (f"⚙️ Backend agent ko de diya gaya (id: {tid[:8]})\n"
                f"Status: 'backend status' | Dashboard: http://localhost:8765/status")
    return None


if __name__ == "__main__":
    print(run_backend_command("backend status"))
    start_server(8765)
    while True:
        time.sleep(60)
        agent_manager.save()
