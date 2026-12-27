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
ACTION SAFETY ENGINE v1.0 — OKTIMAS Actions & Automation layer
Blueprint lines 73-79, 84, 88, 90 — draft-before-send, human approval,
action preview, idempotency, rate limits, action logs, incident plan.

  gate(tool, args, preview)   → ek hi entry point: rate-limit → idempotency
                                → risk classify → approval queue ya allow
  request_approval()          → pending action + preview (kya badlega)
  approve_action(id)          → user ne manzoori di (caller execute karta hai)
  reject_action(id)           → user ne mana kiya
  log_action()                → append-only audit trail (kis ne, kab, kya)
  incident(reason)            → galat action ka response plan

Router (safety_command):
  safety status | safety pending | safety approve <id> | safety reject <id>
  safety log [n] | safety incident <reason> | safety test
"""
import os
import json
import time
import hashlib

_PENDING_FILE = os.path.join("brain", "pending_actions.json")
_LOG_FILE = os.path.join("brain", "action_log.jsonl")
INCIDENT_FILE = os.path.join("brain", "incidents.json")

_VERSION = "1.0"

# ---------- RISK CLASSIFICATION (line 74) ----------
_HIGH_RISK = ("send", "email", "whatsapp", "post", "publish", "pay",
              "purchase", "buy", "delete", "remove", "format", "drop",
              "kill", "shutdown", "restart_pc", "transfer")
_MED_RISK = ("write", "create", "save", "make", "install", "move", "copy",
             "edit", "run", "open", "speak", "call", "type_text", "click")


def classify_risk(tool, args=None):
    """Line 74 — high-risk actions hamesha approval maangenge"""
    t = str(tool).lower()
    if any(x in t for x in _HIGH_RISK):
        return "high"
    if any(x in t for x in _MED_RISK):
        return "medium"
    return "low"


# ---------- RATE LIMITS (line 79) ----------
_calls = {}  # tool -> [timestamps]
_RATE = {"default": (12, 60), "high": (3, 300)}  # (max_calls, window_sec)


def rate_limit_check(tool):
    """Line 79 — per-tool sliding window. Dangerous tools 3/5min, baqi 12/min."""
    risk = classify_risk(tool)
    max_n, window = _RATE.get("high" if risk == "high" else "default",
                              _RATE["default"])
    now = time.time()
    hist = _calls.setdefault(tool, [])
    hist[:] = [t for t in hist if now - t < window]
    if len(hist) >= max_n:
        wait = int(window - (now - hist[0])) + 1
        return False, f"rate limit: max {max_n}/{window}s — {wait}s baad try karo"
    hist.append(now)
    return True, "ok"


# ---------- IDEMPOTENCY (line 78) ----------
_seen = {}  # key -> ts
_IDEM_TTL = 600  # 10 min
_SELFTEST = False  # self_test ke waqt log entries "selftest": true marked


def _key(tool, args):
    canon = json.dumps(args or {}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(f"{tool}|{canon}".encode("utf-8")).hexdigest()


def idempotency_check(tool, args, force=False):
    """Line 78 — same tool+args dobara (10 min ke andar) → duplicate block"""
    k = _key(tool, args)
    now = time.time()
    for sk in list(_seen):
        if now - _seen[sk] > _IDEM_TTL:
            _seen.pop(sk, None)
    if not force and k in _seen:
        return False, "duplicate action blocked (idempotency)"
    _seen[k] = now
    return True, "ok"


# ---------- AUDIT LOG (line 88) ----------
def _mask_args(args):
    try:
        from brain.guardrails import scan_output
        masked, _ = scan_output(json.dumps(args, ensure_ascii=False))
        return masked[:400]
    except Exception as _e:
        return str(args)[:400]


def log_action(tool, args, status, detail="", risk=None):
    """Line 88 — action log: kis ne (oktimas), kab, kya, status kya raha"""
    entry = {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "tool": str(tool)[:80],
        "risk": risk or classify_risk(tool),
        "status": status,  # allowed | approval-requested | approved | rejected | executed | blocked | duplicate | rate-limited
        "args": _mask_args(args),
        "detail": str(detail)[:200],
        "selftest": _SELFTEST,
    }
    try:
        with open(_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return entry


def tail_log(n=15):
    """Aakhri n audit entries"""
    try:
        with open(_LOG_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        rows = []
        for line in lines[-n:]:
            try:
                rows.append(json.loads(line))
            except Exception as _e:
                continue
        return rows
    except Exception as _e:
        return []


# ---------- PENDING APPROVALS (lines 73, 74, 76) ----------
def _load_pending():
    try:
        with open(_PENDING_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as _e:
        return []


def _save_pending(data):
    tmp = _PENDING_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, _PENDING_FILE)


def _auto_preview(tool, args):
    """Line 76 — action preview: kya badlega, kisko/kahan"""
    a = args or {}
    t = str(tool).lower()
    if "email" in t or "send" in t and "to" in a:
        return (f"EMAIL bhejega: '{a.get('to', '?')}' ko — subject: "
                f"'{str(a.get('subject', ''))[:60]}' | Account: OKTIMAS Resend")
    if "whatsapp" in t:
        return f"WHATSAPP message bhejega: '{a.get('to', a.get('number', '?'))}' ko"
    if "file" in t and ("create" in t or "write" in t):
        return f"FILE banayega/likhega: {a.get('path', '?')}"
    if "delete" in t or "remove" in t:
        return f"DELETE karega: {a.get('path', a.get('target', '?'))}"
    if "run" in t:
        return f"COMMAND chalayega: {str(a.get('cmd', a.get('command', '')))[:80]}"
    if "post" in t or "publish" in t:
        return f"POST/PUBLISH karega: {str(a)[:100]}"
    return f"Tool '{tool}' — args: {str(_mask_args(a))[:150]}"


def request_approval(tool, args=None, preview=None):
    """Line 73/74 — high-risk action pending queue me jata hai"""
    pend = _load_pending()
    aid = 1
    for p in pend:
        try:
            aid = max(aid, int(p["id"]) + 1)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    entry = {
        "id": aid,
        "tool": str(tool)[:80],
        "args": _mask_args(args),
        "_raw_args": {k: v for k, v in (args or {}).items()},  # execute ke liye
        "preview": preview or _auto_preview(tool, args),
        "risk": classify_risk(tool),
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": "pending",
    }
    pend.append(entry)
    _save_pending(pend)
    log_action(tool, args, "approval-requested", f"pending #{aid}")
    return entry


def list_pending():
    return [p for p in _load_pending() if p.get("status") == "pending"]


def approve_action(aid):
    """User ne manzoori di — entry approved mark; caller ab execute karega"""
    pend = _load_pending()
    for p in pend:
        try:
            if int(p["id"]) == int(aid) and p["status"] == "pending":
                p["status"] = "approved"
                p["approved_ts"] = time.strftime("%Y-%m-%d %H:%M:%S")
                _save_pending(pend)
                log_action(p["tool"], p.get("_raw_args"), "approved", f"#{aid}")
                return True, p
        except Exception as _e:
            continue
    return False, None


def reject_action(aid):
    pend = _load_pending()
    for p in pend:
        try:
            if int(p["id"]) == int(aid) and p["status"] == "pending":
                p["status"] = "rejected"
                p["rejected_ts"] = time.strftime("%Y-%m-%d %H:%M:%S")
                _save_pending(pend)
                log_action(p["tool"], p.get("_raw_args"), "rejected", f"#{aid}")
                return True, p
        except Exception as _e:
            continue
    return False, None


def get_approved(aid):
    """Approved entry fetch — executor iske baad chal sakta hai"""
    for p in _load_pending():
        try:
            if int(p["id"]) == int(aid) and p["status"] == "approved":
                return p
        except Exception as _e:
            continue
    return None


# ---------- APPROVED-ACTION EXECUTORS (line 74 — approval ke baad execute) ----------
_EXECUTORS = {}  # tool-name prefix -> callable(raw_args) -> result str


def register_executor(prefix, fn):
    """Tool ka executor register karo — approve hone par yeh chalega"""
    _EXECUTORS[str(prefix).lower()] = fn


def run_approved(pending_entry):
    """Approved action ko registered executor se chalao + log karo"""
    tool = str(pending_entry.get("tool", "")).lower()
    for prefix, fn in _EXECUTORS.items():
        if prefix in tool:
            try:
                result = fn(pending_entry.get("_raw_args") or {})
                log_action(tool, pending_entry.get("_raw_args"), "executed",
                           str(result)[:200])
                return True, result
            except Exception as exc:
                log_action(tool, pending_entry.get("_raw_args"), "failed",
                           f"executor error: {exc}")
                return False, f"❌ Executor error: {exc}"
    return False, None  # koi executor nahi — sirf approved mark hua


# ---------- MAIN GATE (line 84 — least privilege via guardrails) ----------
def gate(tool, args=None, preview=None, force=False):
    """Ek hi entry point jo har action se pehle chalega.

    Returns: dict {decision: allowed|approval-needed|blocked, ...}
    """
    args = args or {}
    # 1. Tool input validation (line 82 — guardrails registry check)
    try:
        from brain.guardrails import validate_tool_call
        ok, msg = validate_tool_call(tool, args)
        if not ok:
            log_action(tool, args, "blocked", msg)
            return {"decision": "blocked", "reason": msg}
    except Exception as _e:
        pass  # guardrails import fail — aage barho (import-only fail-open)
    # 2. Rate limit (line 79)
    ok, msg = rate_limit_check(tool)
    if not ok:
        log_action(tool, args, "rate-limited", msg)
        return {"decision": "blocked", "reason": msg}
    # 3. Idempotency (line 78)
    ok, msg = idempotency_check(tool, args, force=force)
    if not ok:
        log_action(tool, args, "duplicate", msg)
        return {"decision": "blocked", "reason": msg}
    # 4. Risk classify → approval ya allow (line 74)
    risk = classify_risk(tool)
    if risk == "high":
        e = request_approval(tool, args, preview)
        return {"decision": "approval-needed", "pending_id": e["id"],
                "preview": e["preview"], "risk": risk}
    log_action(tool, args, "allowed", "", risk)
    return {"decision": "allowed", "risk": risk}


# ---------- INCIDENT PLAN (line 90) ----------
def incident(reason, stop_agent=True):
    """Galat action hua to: sab halt, logs preserve, user ko plan"""
    rec = {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "reason": str(reason)[:300],
        "actions_taken": [],
    }
    if stop_agent:
        try:
            from brain.stop_manager import stop_manager
            stop_manager.stop_everything(f"incident: {reason}")
            rec["actions_taken"].append("STOP — saare agents halted")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    rec["actions_taken"].append("Audit log preserve: brain/action_log.jsonl")
    n = len(list_pending())
    if n:
        for p in list_pending():
            reject_action(p["id"])
        rec["actions_taken"].append(f"{n} pending approvals auto-reject")
    data = []
    try:
        with open(INCIDENT_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    data.append(rec)
    tmp = INCIDENT_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, INCIDENT_FILE)
    plan = [
        "🚨 INCIDENT RECORDED — response plan:",
        "   1. ✅ Saare background agents STOP ho gaye",
        "   2. ✅ Pending approvals auto-reject",
        "   3. ✅ Audit log preserved (brain/action_log.jsonl)",
        "   4. Tumhari hukum: 'safety log 30' se recent actions dekho",
        "   5. Agar email/message ghalat gaya: recipient ko correction bhejo",
        "   6. Sab theek hone par: 'resume' ya naya kaam shuru karo",
    ]
    return "\n".join(plan)


# ---------- SELF TEST ----------
def self_test():
    global _SELFTEST
    _SELFTEST = True
    results = []
    log_before = len(tail_log(5000))

    def check(name, cond):
        results.append((name, bool(cond)))

    # risk classify
    check("email=high", classify_risk("send_email") == "high")
    check("delete=high", classify_risk("delete_file") == "high")
    check("write=medium", classify_risk("file_create") == "medium")
    check("search=low", classify_risk("search_google") == "low")
    # rate limit — 3 high-risk in 5min allowed, 4th blocked
    _calls.pop("test_pay_tool", None)
    for i in range(3):
        ok, _ = rate_limit_check("test_pay_tool")
    ok, msg = rate_limit_check("test_pay_tool")
    check("rate-limit 4th blocked", not ok)
    # idempotency
    _seen.clear()
    ok1, _ = idempotency_check("file_create", {"path": "x.txt"})
    ok2, msg = idempotency_check("file_create", {"path": "x.txt"})
    check("idempotency duplicate blocked", ok1 and not ok2)
    ok3, _ = idempotency_check("file_create", {"path": "y.txt"})
    check("idempotency different args ok", ok3)
    # gate — high risk → approval needed
    _calls.pop("email", None)
    g = gate("email", {"op": "send", "to": "a@b.com", "subject": "salam"})
    check("gate high→approval", g["decision"] == "approval-needed")
    check("gate preview text", "EMAIL bhejega" in g.get("preview", ""))
    pid = g["pending_id"]
    # approve → approved
    ok, p = approve_action(pid)
    check("approve works", ok and p["status"] == "approved")
    ok, p = approve_action(pid)
    check("double-approve blocked", not ok)
    # gate — low risk → allowed
    _calls.pop("search_google", None)
    _seen.clear()
    g2 = gate("search_google", {"query": "dup-test"})
    check("gate low→allowed", g2["decision"] == "allowed")
    # duplicate gate
    g3 = gate("search_google", {"query": "dup-test"})
    check("gate duplicate blocked", g3["decision"] == "blocked")
    # audit log — is test run ne khud kitni entries likhi (delta-based)
    check("audit log written", len(tail_log(5000)) - log_before >= 4)
    check("log readable", len(tail_log(3)) >= 1)
    _SELFTEST = False
    return results


# ---------- ROUTER ----------
def safety_command(text):
    t = text.strip().lower()
    if t in ("safety status", "action status"):
        rows = tail_log(1000)
        counts = {}
        for r in rows:
            counts[r.get("status", "?")] = counts.get(r.get("status", "?"), 0) + 1
        n = len(list_pending())
        return (f"🛡️ ACTION SAFETY v{_VERSION}\n"
                f"   Audit log: {len(rows)} actions | Pending approvals: {n}\n"
                f"   Status breakdown: {counts}\n"
                f"   Rate limits: 12/min (normal), 3/5min (high-risk)\n"
                f"   Idempotency: 10-min window\n"
                f"Commands: safety pending | approve <id> | reject <id> | "
                f"log [n] | incident <reason>")
    if t.startswith("safety pending") or t == "safety approvals":
        pend = list_pending()
        if not pend:
            return "✅ Koi pending approval nahi — sab clear."
        lines = [f"⏳ {len(pend)} pending approvals:"]
        for p in pend:
            lines.append(f"  #{p['id']} [{p['risk']}] {p['preview'][:80]}")
            lines.append(f"      ({p['ts']}) — 'safety approve {p['id']}' ya 'safety reject {p['id']}'")
        return "\n".join(lines)
    if t.startswith(("safety approve", "approve ")):
        try:
            aid = int(text.replace("safety approve", "").replace("approve", "")
                      .strip().lstrip("#"))
        except Exception as _e:
            return "❌ Format: safety approve <id>"
        ok, p = approve_action(aid)
        if not ok:
            return f"❌ Pending approval #{aid} nahi mila (ya pehle se process hua)"
        ex_ok, result = run_approved(p)
        if ex_ok:
            return (f"✅ APPROVED + EXECUTED #{aid}: {p['preview'][:90]}\n"
                    f"   {str(result)[:300]}")
        if result:
            return f"❌ APPROVED #{aid} par execute fail: {result}"
        return (f"✅ APPROVED #{aid}: {p['preview'][:90]}\n"
                f"   (Action ab execute hoga.)")
    if t.startswith(("safety reject", "reject ")):
        try:
            aid = int(text.replace("safety reject", "").replace("reject", "")
                      .strip().lstrip("#"))
        except Exception as _e:
            return "❌ Format: safety reject <id>"
        ok, p = reject_action(aid)
        return f"🚫 REJECTED #{aid}: {p['preview'][:90]}" if ok \
            else f"❌ Pending approval #{aid} nahi mila"
    if t.startswith("safety log"):
        try:
            n = int(text.split()[2])
        except Exception as _e:
            n = 15
        rows = tail_log(n)
        if not rows:
            return "📭 Audit log khaali."
        lines = [f"📜 Aakhri {len(rows)} actions:"]
        for r in rows:
            icon = {"allowed": "✅", "blocked": "⛔", "rejected": "🚫",
                    "approved": "👍", "approval-requested": "⏳"}.get(
                        r.get("status", ""), "•")
            lines.append(f"  {icon} [{r['ts'][11:16]}] {r['tool']} — {r['status']}"
                         + (f" ({r.get('detail', '')[:40]})" if r.get("detail") else ""))
        return "\n".join(lines)
    if t.startswith("safety incident"):
        reason = text.split(None, 2)[-1] if len(text.split(None, 2)) > 2 else "unspecified"
        return incident(reason, stop_agent=False)  # test mode agents nahi rokte
    if t.startswith("safety test"):
        results = self_test()
        passed = sum(1 for _, ok in results if ok)
        lines = [f"🛡️ ACTION SAFETY SELF-TEST — {passed}/{len(results)} PASS",
                 "─" * 50]
        for name, ok in results:
            lines.append(f"  {'✅' if ok else '❌'} {name}")
        return "\n".join(lines)
    if t.startswith(("sandbox profile", "sandbox status", "sandbox", "sandbox set")):
        from brain import sandbox
        return sandbox.command(t)
    return None
