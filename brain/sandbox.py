"""
OKTIMAS SANDBOX v1.0 — risky command profiles (blueprint #11 safety)
====================================================================
Blueprint: "sandbox profile for risky commands".
- Profiles: strict | standard | open (state brain/sandbox.json, default
  standard — wahi existing behaviour + warn, break nahi karta)
- PURE classifier sandbox_check(cmd) — destructive pattern detect
  (reboot/registry/netsh/format/rm-rf/curl|ps enc/eval) — offline test
- Gate `_sh()` (pc_auto_core) par: strict DENY, standard WARN+audit,
  open pass-through
Router (safety_command se): sandbox status | sandbox profile <name>
"""
import os
import json
import time

# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter(
        "%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s",
                       file, lineno, type(exc).__name__, exc)


SANDBOX_FILE = os.path.join("brain", "sandbox.json")
PROFILES = ("strict", "standard", "open")

# (label, tuple of patterns) — lowercase match on command text
SANDBOX_RULES = (
    ("shutdown/reboot", ("shutdown ", "shutdown.exe", "restart_pc", "/r /t 0")),
    ("registry-write", ("reg add ", "regedit /s", "reg import")),
    ("network-config", ("netsh ", "route add", "ipconfig /release")),
    ("disk-destructive", ("format ", "diskpart", "del /s /q", "rm -rf",
                          "cipher /w", "rd /s /q")),
    ("download-execute", ("| iex", "| iex ", "invoke-expression",
                          "powershell -enc", "encodedcommand",
                          "curl |", "curl |sh", "irm | iex")),
    ("eval-in-code", ("__import__(", "eval(compile(", "exec(compile(")),
)


def _load_profile():
    try:
        with open(SANDBOX_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        p = str(d.get("profile", "")).lower()
        return p if p in PROFILES else "standard"
    except Exception as e:
        _sf_log(__file__, 0, e)
        return "standard"


def _save_profile(name):
    try:
        os.makedirs(os.path.dirname(SANDBOX_FILE), exist_ok=True)
        with open(SANDBOX_FILE, "w", encoding="utf-8") as f:
            json.dump({"profile": str(name), "ts":
                       time.strftime("%Y-%m-%d %H:%M")}, f, indent=1)
    except Exception as e:
        _sf_log(__file__, 0, e)


def sandbox_check(cmd, profile=None):
    """Pure: (verdict, hits). verdict: 'deny' | 'warn' | 'ok'.

    - strict: koi rule hit → DENY (execute NAHI hoga)
    - standard: hit → WARN (audit + chalta hai — breaking nahi)
    - open: hamesha ok (Hassan ke khud ke tools ke liye)
    """
    p = profile or _load_profile()
    if p == "open":
        return "ok", []
    low = str(cmd or "").casefold()
    hits = []
    for label, pats in SANDBOX_RULES:
        for k in pats:
            if k in low:
                hits.append(f"{label}: '{k}'")
                break
    if not hits:
        return "ok", []
    return ("deny" if p == "strict" else "warn"), hits


def before_shell(cmd):
    """_sh() gate — GPLv (deny, warn). deny → (False, msg)."""
    verdict, hits = sandbox_check(cmd)
    if verdict == "ok":
        return True, ""
    label = "; ".join(hits[:3])
    if verdict == "deny":
        return False, (f"🛑 SANDBOX STRICT DENY — risky command block: "
                       f"{label}\n   ('sandbox profile standard' se wapas "
                       f"warn-only mode, ya Hassan khud approve kare)")
    try:
        with open(SANDBOX_FILE + ".audit", "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%d %H:%M:%S"),
                                "cmd": str(cmd)[:180], "hits": hits},
                               ensure_ascii=False) + "\n")
    except Exception as e:
        _sf_log(__file__, 0, e)
    return True, f"⚠️ SANDBOX WARN ({label})"


def command(text=""):
    t = str(text or "").strip().lower()
    parts = t.split()
    if t in ("", "status", "sandbox status"):
        p = _load_profile()
        mode = {"strict": "— strict: risky DENY",
                "standard": "— warn-only (warn + audit, kaam chalta hai)",
                "open": "— open (koi check nahi)"}[p]
        return f"🧱 SANDBOX PROFILE: {p.upper()} {mode}"
    name = ""
    for sub in ("profile", "set"):
        if sub in parts:
            i = parts.index(sub)
            if len(parts) > i + 1:
                name = parts[i + 1]
                break
    if name not in PROFILES:
        return f"❌ Profile sirf: {', '.join(PROFILES)} — 'sandbox profile <name>'"
    _save_profile(name)
    mode = {"strict": "risky commands DENY",
            "standard": "warn-only + audit",
            "open": "bila check (in-house tooling)"}[name]
    return f"🧱 Sandbox = {name.upper()} ({mode})"


if __name__ == "__main__":
    print(command("status"))
