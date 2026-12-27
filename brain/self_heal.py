"""
OKTIMAS SELF-HEAL & AUTO-DEBUG ENGINE v1.0 — KHUD ILAAJ
======================================================================
Hassan ka hukam: "AI apni khud ki errors khud theek kare — self-healing."
Yeh engine runtime crashes PAKADTA hai, DIAGNOSE karta hai, aur SAFE
auto-fixes APPLY karta hai. Teeno levels:

  LEVEL 1 (auto, safe): environment/runtime fixes
    - ModuleNotFoundError → pip install (reversible)
    - UnicodeEncodeError cp1252 → stdout utf-8 reconfigure
    - 401/403 API auth → key_manager se next key rotate suggestion
    - port in use → alternate port suggestion
  LEVEL 2 (auto, logged): crash report + same-thread retry advise
  LEVEL 3 (ORDER-GATE): structural code fixes — sirf PROPOSAL, apply
    sirf Hassan's explicit 'devstudio hokam <id>' par.

Install: selfheal install → sys.excepthook + threading.excepthook
(threads me crash = backend agents ke liye critical).
Log: brain/self_heal_log.json (har diagnosis + fix recorded)

  - analyze(tb_text)        — error classify + diagnosis
  - heal_exception(e)       — full pipeline: analyze → auto-fix → report
  - install_hook()          — global hooks lagao
  - heal_log()              — recent heal history
  - selfheal_command(text)  — router
"""
import io
import json
import os
import re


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

import sys
import time
import traceback
import subprocess
import threading

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

LOG_FILE = os.path.join("brain", "self_heal_log.json")
_MAX_LOG = 200


def _load_log():
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return []


def _save_log(entries):
    try:
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        tmp = LOG_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(entries[-_MAX_LOG:], f, ensure_ascii=False, indent=1)
        os.replace(tmp, LOG_FILE)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _record(entry):
    log = _load_log()
    log.append(entry)
    _save_log(log)


# ============================================================
# DIAGNOSIS — traceback classify
# ============================================================
_RULES = [
    {"sig": r"ModuleNotFoundError: No module named '([\w\.\-]+)'",
     "kind": "missing_module",
     "fix": "pip_install"},
    {"sig": r"UnicodeEncodeError: 'charmap' codec can't encode",
     "kind": "unicode_console",
     "fix": "reconfigure_utf8"},
    {"sig": r"UnicodeDecodeError",
     "kind": "unicode_decode",
     "fix": "advise_only"},
    {"sig": r"401|Unauthorized|Invalid API key",
     "kind": "auth_fail",
     "fix": "key_rotate"},
    {"sig": r"429|Rate limit",
     "kind": "rate_limit",
     "fix": "advise_only"},
    {"sig": r"JSONDecodeError|Expecting value: line 1 column 1",
     "kind": "json_parse",
     "fix": "advise_only"},
    {"sig": r"ConnectionError|Max retries exceeded|Timeout",
     "kind": "network",
     "fix": "advise_only"},
    {"sig": r"PermissionError|Access is denied",
     "kind": "permission",
     "fix": "advise_only"},
    {"sig": r"address already in use|Only one usage of each socket",
     "kind": "port_busy",
     "fix": "advise_only"},
    {"sig": r"FileNotFoundError",
     "kind": "file_missing",
     "fix": "advise_only"},
    {"sig": r"FileExistsError",
     "kind": "file_exists",
     "fix": "advise_only"},
    {"sig": r"MemoryError",
     "kind": "oom",
     "fix": "advise_only"},
    {"sig": r"KeyError: '([\w]+)'",
     "kind": "key_error",
     "fix": "advise_only"},
    {"sig": r"IndexError: list index out of range",
     "kind": "index_error",
     "fix": "advise_only"},
    {"sig": r"AttributeError: module '([\w\.]+)' has no attribute",
     "kind": "api_change",
     "fix": "advise_only"},
]


def analyze(tb_text):
    """Traceback text → diagnosis dict."""
    d = {"kind": "unknown", "fix": "none", "module": None,
         "detail": tb_text.strip().splitlines()[-1][:160] if tb_text.strip() else "",
         "severity": "medium"}
    for r in _RULES:
        m = re.search(r["sig"], tb_text)
        if m:
            d["kind"] = r["kind"]
            d["fix"] = r["fix"]
            if r["kind"] == "missing_module":
                d["module"] = m.group(1)
            if r["kind"] in ("network", "rate_limit"):
                d["severity"] = "low"
            if r["kind"] in ("oom", "permission"):
                d["severity"] = "high"
            break
    return d


# ============================================================
# AUTO-FIXES (Level 1 — safe)
# ============================================================
def _fix_pip_install(module):
    pkg = module.split(".")[0]
    try:
        res = subprocess.run([sys.executable, "-m", "pip", "install", pkg],
                             capture_output=True, text=True, timeout=240)
        ok = res.returncode == 0
        tail = (res.stdout or res.stderr or "").strip().splitlines()
        return ok, (f"pip install {pkg} " + ("✅ successful" if ok else "❌ fail")
                    + (f" — {tail[-1][:100]}" if tail else ""))
    except Exception as e:
        return False, f"pip install {pkg} error: {e}"


def _fix_reconfigure_utf8():
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        return True, "stdout/stderr UTF-8 reconfigure ✅ (emoji ab print honge)"
    except Exception as e:
        return False, f"utf-8 reconfigure fail: {e}"


def _fix_key_rotate():
    try:
        from brain.key_manager import key_manager
        rotated = []
        for prov, keys in key_manager.keys.items():
            for k in keys:
                key_manager.mark_failed(prov, k, cooldown_seconds=300)
                rotated.append(prov)
                break
        if rotated:
            return True, f"keys cooldown marked: {', '.join(sorted(set(rotated)))} — next call fresh key use karega"
        return False, "koi key load nahi hui (.env check karo)"
    except Exception as e:
        return False, f"key rotate error: {e}"


def attempt_auto_fix(d):
    """Diagnosis par safe auto-fix. (applied, message)."""
    kind = d.get("fix")
    if kind == "pip_install" and d.get("module"):
        return _fix_pip_install(d["module"])
    if kind == "reconfigure_utf8":
        return _fix_reconfigure_utf8()
    if kind == "key_rotate":
        return _fix_key_rotate()
    return False, _advice_for(d)


def _advice_for(d):
    kind = d["kind"]
    adv = {
        "network": "network issue — internet/API down. Retry with backoff (backend agents ye khud karte hain).",
        "rate_limit": "rate limit — thora ruko ya doosra provider use karo (LLM chain auto-fallback).",
        "json_parse": "API ne invalid JSON diya — truncation/limit. Response size ghumao ya doosra model try karo.",
        "permission": "Access denied — file khuli hai (Excel/Word band karo) ya admin chahiye.",
        "port_busy": "port occupied — 'system kill_port <port>' ya doosra port use karo.",
        "file_missing": "file path check karo — relative vs absolute path.",
        "oom": "RAM full — 'system doctor' chalao, memory hogs band karo.",
        "key_error": "dict key missing — API response format badla hai (upstream).",
        "api_change": "library ka API badal gaya — version pin ya code update (devstudio se).",
        "unicode_decode": "file encoding utf-8 nahi — open(..., encoding='utf-8', errors='replace') use karo.",
        "index_error": "empty list par [0] — result empty hone ka case handle karo.",
        "unknown": "diagnosis unknown — traceback self_heal_log.json mein saved, manually dekho.",
    }
    return adv.get(kind, adv["unknown"])


# ============================================================
# PUBLIC: heal_exception
# ============================================================
def heal_exception(exc=None, tb_text=None):
    """Full pipeline. exc ya tb_text me se jo mile."""
    if tb_text is None:
        if exc is None:
            return "❌ exc ya traceback text do"
        tb_text = "".join(traceback.format_exception(
            type(exc), exc, exc.__traceback__))
    d = analyze(tb_text)
    applied, msg = attempt_auto_fix(d)
    entry = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "kind": d["kind"],
             "severity": d["severity"], "detail": d["detail"],
             "fix_applied": applied, "fix_msg": msg}
    _record(entry)
    icon = "🔧" if applied else "💡"
    status = "AUTO-FIX APPLIED" if applied else "ADVICE (auto-fix nahi)"
    lines = [f"{icon} SELF-HEAL — {status}", "─" * 46,
             f"  Error kind : {d['kind']} (severity: {d['severity']})",
             f"  Detail     : {d['detail']}",
             f"  Action     : {msg}"]
    if not applied and d["fix"] == "advise_only":
        lines.append("  🛡️ Structural fix ORDER-GATE ke peechay hai — "
                     "'devstudio hokam <id>' par apply hoga.")
    return "\n".join(lines)


# ============================================================
# GLOBAL HOOKS
# ============================================================
_installed = False


def _hook(args):
    """threading.excepthook handler."""
    try:
        report = heal_exception(tb_text="".join(
            traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback)))
        print(f"\n[SelfHeal] thread '{args.thread.name if args.thread else '?'}' crash:\n{report}\n")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _sys_hook(exc_type, exc_value, exc_tb):
    try:
        report = heal_exception(tb_text="".join(
            traceback.format_exception(exc_type, exc_value, exc_tb)))
        print(f"\n[SelfHeal] main crash:\n{report}\n")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    sys.__excepthook__(exc_type, exc_value, exc_tb)


def install_hook():
    """sys + threading excepthook lagao. Idempotent."""
    global _installed
    threading.excepthook = _hook
    sys.excepthook = _sys_hook
    if not _installed:
        _installed = True
        return ("✅ SELF-HEAL hooks installed — ab har uncaught crash (main + "
                "threads/daemons) auto-diagnose hoga. Log: brain/self_heal_log.json")
    return "✅ SELF-HEAL hooks already active."


def heal_log(n=8):
    log = _load_log()
    if not log:
        return "📜 SELF-HEAL LOG: koi entry nahi — system clean (ya hooks install nahi hue)."
    lines = [f"📜 SELF-HEAL LOG — last {min(n, len(log))}/{len(log)} entries", "─" * 46]
    for e in log[-n:][::-1]:
        icon = "🔧" if e.get("fix_applied") else "💡"
        lines.append(f"{icon} {e['ts']} [{e['kind']}] {e['detail'][:80]}")
        lines.append(f"    → {e['fix_msg'][:110]}")
    return "\n".join(lines)


# ============================================================
# ROUTER
# ============================================================
def selfheal_command(text=""):
    t = (text or "").strip().lower()
    parts = t.split()
    if not t or t == "status":
        return ("🩹 SELF-HEAL ENGINE — status\n" + "─" * 46 +
                f"\n  Hooks installed : {'✅ yes' if _installed else '❌ no (selfheal install karo)'}"
                f"\n  Log entries     : {len(_load_log())} (brain/self_heal_log.json)"
                f"\n  Known patterns  : {len(_RULES)} error signatures"
                "\n  Rules: auto-fix = safe env fixes only | code fix = ORDER-GATE (hukam par)")
    if t in ("install", "on", "enable"):
        return install_hook()
    if t in ("log", "history"):
        n = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 8
        return heal_log(n)
    if parts[0] == "test" and len(parts) > 1:
        # developer test: simulate error kind
        kind = parts[1]
        fake = {"missing_module": "ModuleNotFoundError: No module named 'fakerlib'",
                "unicode_console": "UnicodeEncodeError: 'charmap' codec can't encode character",
                "auth_fail": "HTTP 401 Unauthorized: Invalid API key",
                "port_busy": "OSError: [WinError 10048] address already in use",
                "oom": "MemoryError"}.get(kind)
        if not fake:
            return f"❌ test kinds: missing_module/unicode_console/auth_fail/port_busy/oom"
        return heal_exception(tb_text=f"Traceback:\n  File x.py\n{fake}")
    return ("❌ Commands: 'selfheal status' | 'selfheal install' | 'selfheal log' [n] "
            "| 'selfheal test <kind>'")
