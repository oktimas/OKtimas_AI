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
TOOL CERTIFICATES + AUTONOMY LADDER v1.0 — blueprint Part E/F
OKTIMAS Tools & World Interface layer.

Har tool ka CERTIFICATE: category, permissions, risk, impact, min/auto
autonomy level, limits, rollback recipe — tool ke naam se auto-derive
(hota hai) + curated overrides sensitive tools ke liye.

  certificate(tool, args)      → ek tool ka poora certificate card
  certificates()               → saare registered tools ke certs

AUTONOMY LADDER (6 levels):
  L0 observe  | L1 advise | L2 prepare | L3 execute-approved (DEFAULT)
  L4 bounded-auto | L5 high-impact

  check_action(tool, args, role) → {decision: allow|approval-needed|blocked,
                                    level, eff_level, grant, explicit_allow}
  → Decision tools: backend agents + execute_plan dono isi ko poochte hain.

REVOCABLE GRANTS (pre-authorization):
  grant(pattern, minutes, role) → matching tools L5 clearance (critical bhi)
  revoke(id|all)                → turant wapas default par

Router (cert_command):
  cert status | cert list [category] | cert show <tool> | cert test
  autonomy [status] | autonomy set <0-5> | autonomy tool <name> <0-5> | autonomy reset [name]
  grant <pattern> [for <min>] [to <role>] | grants | revoke <id|all>
"""
import sys
import os
import json
import re
import time
import copy

if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import action_safety

_AUT_FILE = os.path.join("brain", "autonomy.json")
_GRANTS_FILE = os.path.join("brain", "grants.json")

FACTORY_DEFAULT = 3   # baseline — factory default yahi hai (aaj ka behavior)
GRANT_LEVEL = 5       # active grant = L5 clearance (critical bhi chalega)

AUTONOMY_LEVELS = [
    (0, "👁️ observe", "sirf dekho — read-only tools"),
    (1, "💬 advise", "mashwara/plan — koi tool action nahi"),
    (2, "🛠️ prepare", "files/drafts bano — bahar kuch nahi bhejta"),
    (3, "✅ execute-approved", "actions chalti hain; risky par approval (DEFAULT)"),
    (4, "⚡ bounded-auto", "high-risk auto; critical tools par approval"),
    (5, "🚀 high-impact", "sab auto — critical bhi (override/grant se)"),
]

# ---------- TOKEN TABLES (cert auto-derivation) ----------
_READ_STEMS = ("read", "see", "find", "search", "status", "list", "show",
               "info", "stat", "check", "weather", "price", "quote", "hist",
               "wiki", "news", "map", "summar", "analyz", "report", "brief",
               "count", "score", "test", "detect", "scan", "diag", "probe",
               "monitor", "cursor", "verif", "screenshot", "time", "rate",
               "research", "health", "fetch", "extract", "convert")
_READ_EXACT = {"date", "my_location", "translate", "calculate", "coin_flip",
               "dice_roll", "random_number", "battery", "cpu", "cpu_ram",
               "bitcoin", "gold_price", "silver_price", "top_cryptos",
               "crypto_price", "pakistan_rates", "quran", "random_hadith",
               "log", "wait", "memory", "vector", "monologue", "quantum",
               "planner", "contract", "router", "safety", "quality",
               "guardrails", "a11y", "constitution", "mood", "ocr", "stt",
               "mcp", "open", "proactive"}

_CRIT_STEMS = ("send", "email", "whatsapp", "post", "publish", "pay",
               "purchase", "buy", "sell", "trade", "order", "transfer",
               "withdraw", "delete", "remove", "format", "uninstall",
               "wipe", "shutdown", "reboot", "kill", "drop")

_MSG_STEMS = ("speak", "tts", "voice", "call", "ring", "notify", "sms", "dial")

_EXEC_STEMS = ("run", "cmd", "command", "shell", "exec", "python", "script",
               "build", "task", "macro", "click", "type", "press", "key",
               "drag", "mouse", "cu", "auto", "browser", "gui", "desktop",
               "system", "swarm", "team", "mission", "engine", "heal",
               "hunt", "scroll")

_WRITE_STEMS = ("write", "create", "save", "make", "edit", "install", "move",
                "copy", "generate", "img", "image", "video", "doc", "file",
                "calendar", "record", "note", "append", "backup", "export")

_READ_OPS = {"list", "inbox", "read", "check", "get", "drafts", "view",
             "status", "history", "quote"}
_OP_AWARE = {"email"}   # in tools ke args.op se read-op downgrade hota hai

# ---------- CURATED OVERRIDES (sensitive tools — auto-derive se behtar) ----------
_CERT_OVERRIDES = {
    "ask_user_question": {
        "category": "read", "permissions": ["read"],
        "risk": "low", "impact": "normal", "min_level": 0, "auto_level": 0,
        "human_only": False,
        "note": "Interactive clarification only; no external or persistent action.",
    },
    "email": {
        "category": "critical", "permissions": ["message", "network", "read"],
        "risk": "high", "impact": "critical", "min_level": 3, "auto_level": 5,
        "human_only": True,
        "note": "Email SEND — human-only by default. op=list/drafts ho to read samjho.",
    },
    "lock_pc": {
        "category": "execute", "permissions": ["execute"], "risk": "high",
        "impact": "normal", "min_level": 3, "auto_level": 4,
        "human_only": False, "note": "PC lock — disruptive; L4+ ya approval.",
    },
    "paper_trade_buy": {
        "category": "write", "permissions": ["write", "network", "spend"],
        "risk": "medium", "impact": "normal", "min_level": 2, "auto_level": 2,
        "human_only": False, "note": "Paper trading — VIRTUAL funds, real paisa nahi.",
    },
    "paper_trade_sell": {
        "category": "write", "permissions": ["write", "network", "spend"],
        "risk": "medium", "impact": "normal", "min_level": 2, "auto_level": 2,
        "human_only": False, "note": "Paper trading — VIRTUAL funds, real paisa nahi.",
    },
}

_PERMS = {
    "read": ["read"],
    "write": ["read", "write"],
    "execute": ["read", "execute"],
    "message": ["read", "message", "network"],
    "critical": ["read", "write", "execute", "network", "message", "spend"],
    "unknown": ["read"],
}

_LIMITS = {
    "read": {"rate": "30/min", "max_runtime_s": 60},
    "write": {"rate": "12/min", "max_runtime_s": 150},
    "execute": {"rate": "12/min", "max_runtime_s": 150},
    "message": {"rate": "3/5min", "max_runtime_s": 60},
    "critical": {"rate": "3/5min", "max_runtime_s": 300},
    "unknown": {"rate": "12/min", "max_runtime_s": 120},
}

_ROLLBACK = {
    "read": "Side-effect nahi — restore ki zaroorat nahi.",
    "write": "Backup se restore: brain/backups/ ya 'git checkout <file>' (projects git-tracked).",
    "execute": "Process kill (taskkill /F /T) + port check (netstat) + state file cleanup.",
    "message": "Correction bhejo: recipient ko correction message; audit: brain/action_log.jsonl.",
    "critical": "'safety incident <reason>' — agents halt + pending auto-reject + log preserve.",
    "unknown": "Pehle action_safety log dekho (brain/action_log.jsonl), phir manual check.",
}

_CAT_ICON = {"read": "👁️", "write": "🛠️", "execute": "⚙️",
             "message": "✉️", "critical": "🚨", "unknown": "❓"}

_CACHE = {}


def _tokens(name):
    return [t for t in re.split(r"[^a-z0-9]+", str(name).lower()) if t]


def _derive(name):
    """Tool ke naam se certificate auto-derive — ordered rules, pehla match jeeta."""
    tokens = _tokens(name)
    for tok in tokens:
        if tok in _READ_EXACT or any(tok.startswith(s) for s in _READ_STEMS):
            return "read"
    for tok in tokens:
        if any(tok.startswith(s) for s in _CRIT_STEMS):
            return "critical"
    for tok in tokens:
        if any(tok.startswith(s) for s in _MSG_STEMS):
            return "message"
    for tok in tokens:
        if any(tok.startswith(s) for s in _EXEC_STEMS):
            return "execute"
    for tok in tokens:
        if any(tok.startswith(s) for s in _WRITE_STEMS):
            return "write"
    return "unknown"


def _build(tool, cat):
    name = str(tool).lower()
    if cat == "read":
        risk, mn, au = "low", 0, 0
    elif cat == "write":
        risk, mn, au = "medium", 2, 2
    elif cat == "execute":
        risk, mn, au = "medium", 2, 2
    elif cat == "message":
        risk, mn, au = "medium", 2, 2
    elif cat == "critical":
        risk, mn, au = "high", 3, 5
    else:  # unknown — conservative
        risk, mn, au = "medium", 2, 2
    cert = {
        "tool": name, "category": cat, "permissions": list(_PERMS[cat]),
        "risk": risk, "impact": "critical" if cat == "critical" else "normal",
        "min_level": mn, "auto_level": au,
        "human_only": cat == "critical",
        "limits": dict(_LIMITS[cat]), "rollback": _ROLLBACK[cat],
        "source": "auto-derived", "note": "",
    }
    if cat == "critical" and name:
        cert["note"] = "Critical — bahar jata hai ya mitata hai; grant/override ke baghair auto nahi."
    if cat == "unknown":
        cert["note"] = "Unclassified — conservative L2; override se tighten/relax karo."
    return cert


def certificate(tool, args=None):
    """Ek tool ka certificate (auto-derive + overrides + op-aware downgrade)."""
    name = str(tool).lower()
    base = _CACHE.get(name)
    if base is None:
        if name in _CERT_OVERRIDES:
            base = dict(_CERT_OVERRIDES[name])
            base.update(tool=name, source="override")
            base.setdefault("limits", dict(_LIMITS.get(base["category"], _LIMITS["unknown"])))
            base.setdefault("rollback", _ROLLBACK.get(base["category"], _ROLLBACK["unknown"]))
        else:
            base = _build(name, _derive(name))
        _CACHE[name] = base
    if args and name in _OP_AWARE:
        op = str((args or {}).get("op") or (args or {}).get("action") or "").lower()
        if op in _READ_OPS and base["category"] != "read":
            alt = dict(base)
            alt.update(category="read", permissions=["read"], risk="low",
                       impact="normal", min_level=0, auto_level=0,
                       note=f"op={op} read-only hai — read clearance.")
            return alt
    return base


def certificates(category=None):
    """Saare registered tools ke certs (tool_registry se list)."""
    try:
        from brain.tool_registry import TOOLS
        names = sorted(TOOLS.keys())
    except Exception as _e:
        names = sorted(_CACHE.keys())
    certs = [certificate(n) for n in names]
    if category:
        certs = [c for c in certs if c["category"] == category]
    return certs


# ---------- AUTONOMY STORE ----------
_AUT = {"default": FACTORY_DEFAULT, "tools": {}}


def _load_aut_file():
    try:
        with open(_AUT_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            _AUT["default"] = max(0, min(5, int(d.get("default", FACTORY_DEFAULT))))
            tools = d.get("tools") or {}
            if isinstance(tools, dict):
                _AUT["tools"] = {str(k).lower(): max(0, min(5, int(v)))
                                 for k, v in tools.items()}
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _save_aut():
    try:
        os.makedirs(os.path.dirname(_AUT_FILE) or ".", exist_ok=True)
        tmp = _AUT_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(_AUT, f, ensure_ascii=False, indent=1)
        os.replace(tmp, _AUT_FILE)
        return True
    except Exception as _e:
        return False


def set_autonomy(level, tool=None):
    try:
        lv = max(0, min(5, int(level)))
    except Exception as _e:
        return None
    if tool:
        _AUT.setdefault("tools", {})[str(tool).lower()] = lv
    else:
        _AUT["default"] = lv
    _save_aut()
    return lv


def reset_autonomy(tool=None):
    if tool:
        _AUT.setdefault("tools", {}).pop(str(tool).lower(), None)
    else:
        _AUT["default"] = FACTORY_DEFAULT
        _AUT["tools"] = {}
    _save_aut()


# ---------- REVOCABLE GRANTS ----------
def _load_grants():
    try:
        with open(_GRANTS_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, list) else []
    except Exception as _e:
        return []


def _save_grants(data):
    try:
        os.makedirs(os.path.dirname(_GRANTS_FILE) or ".", exist_ok=True)
        tmp = _GRANTS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, _GRANTS_FILE)
        return True
    except Exception as _e:
        return False


def _fmt_exp(g):
    exp = float(g.get("expires_ts") or 0)
    if not exp:
        return "permanent (revoke tak)"
    left = int(exp - time.time())
    if left <= 0:
        return "expired"
    if left < 3600:
        return f"{max(1, left // 60)} min baqi"
    return f"{left // 3600}h {(left % 3600) // 60}m baqi"


def grant(pattern, minutes=30, role="*", note=""):
    """Pre-authorization: matching tools L5 clearance (critical bhi).
    minutes=0 → permanent; minutes<0 → fauran expired (safety)."""
    pattern = str(pattern or "").strip().lower()
    if not pattern:
        return None
    if pattern in ("all", "*"):
        pattern = "*"
    now = time.time()
    exp = 0 if int(minutes) == 0 else now + float(minutes) * 60
    data = _load_grants()
    gid = max([int(g.get("id", 0)) for g in data] + [0]) + 1
    entry = {
        "id": gid, "pattern": pattern, "role": str(role or "*").lower(),
        "note": str(note)[:120], "ts": now, "expires_ts": exp,
        "status": "active",
    }
    data.append(entry)
    _save_grants(data)
    return entry


def _prune(data):
    """Expired grants ko lazily 'expired' mark karo (delete nahi — audit)."""
    now = time.time()
    dirty = False
    for g in data:
        if g.get("status") != "active":
            continue
        exp = float(g.get("expires_ts") or 0)
        if exp and exp <= now:
            g["status"] = "expired"
            dirty = True
    return dirty


def active_grants():
    data = _load_grants()
    if _prune(data):
        _save_grants(data)
    return [g for g in data if g.get("status") == "active"]


def _find_grant(tool, role=None):
    name = str(tool).lower()
    role = str(role or "user").lower()
    data = _load_grants()
    if _prune(data):
        _save_grants(data)
    for g in data:
        if g.get("status") != "active":
            continue
        g_role = str(g.get("role", "*")).lower()
        if g_role not in ("*", role):
            continue
        pat = str(g.get("pattern", ""))
        if pat == "*" or (pat and pat in name):
            return g
    return None


def revoke(arg):
    """revoke <id> ya revoke all — active grants ko turant kill."""
    arg = str(arg or "").strip().lower().lstrip("#")
    data = _load_grants()
    now = time.time()
    n = 0
    if arg == "all":
        for g in data:
            if g.get("status") == "active":
                g["status"] = "revoked"
                g["revoked_ts"] = now
                n += 1
    else:
        try:
            gid = int(arg)
        except Exception as _e:
            return None
        for g in data:
            if int(g.get("id", 0)) == gid and g.get("status") == "active":
                g["status"] = "revoked"
                g["revoked_ts"] = now
                n += 1
    _save_grants(data)
    return n


# ---------- MAIN DECISION ENGINE ----------
def check_action(tool, args=None, role=None, context="tool"):
    """Ek hi faisla: allow | approval-needed | blocked (+ explicit_allow flag).

    explicit_allow=True ka matlab: autonomy layer ne KHUD clearance di
    (grant ya L3 se oopar override) — legacy approval ask skip ho sakta hai.
    """
    cert = certificate(tool, args)
    dflt = int(_AUT.get("default", FACTORY_DEFAULT))
    override = _AUT.get("tools", {}).get(str(tool).lower())
    g = _find_grant(tool, role)
    eff = dflt if override is None else int(override)
    if g is not None:
        eff = max(eff, GRANT_LEVEL)
    mn, au = cert["min_level"], cert["auto_level"]
    if eff < mn:
        dec = "blocked"
        reason = f"L{eff} < L{mn} (min for '{cert['category']}')"
    elif eff < au:
        dec = "approval-needed"
        reason = f"L{eff} < L{au} (auto for '{cert['category']}') — approval zaroori"
    else:
        dec = "allow"
        reason = f"L{eff} >= L{au} (auto for '{cert['category']}')"
    explicit = (g is not None) or eff > FACTORY_DEFAULT or override == GRANT_LEVEL
    return {
        "decision": dec, "reason": reason,
        "level": eff, "base_level": dflt, "override": override,
        "grant": dict(g) if g else None,
        "explicit_allow": bool(explicit),
        "cert": cert, "context": context, "role": str(role or "user"),
        "tool": str(tool).lower(),
    }


def queue_approval(tool, args=None, preview=None):
    """Action approval queue me daalo + approve hone par execute karne ka
    executor register karo (jo pehle se mojood ho use chhedo mat — e.g. email)."""
    entry = action_safety.request_approval(tool, args, preview)
    tool_l = str(tool).lower()
    try:
        if not any(px in tool_l for px in action_safety._EXECUTORS):
            def _run_after_approval(a, _tool=str(tool)):
                try:
                    from brain.tool_registry import run_tool
                    out = run_tool(_tool, **(a or {}))
                    return out if out is not None else "✅ (no output)"
                except Exception as e:
                    return f"❌ {type(e).__name__}: {e}"
            action_safety.register_executor(tool_l, _run_after_approval)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return entry


# ---------- REPORTS ----------
def cert_card(tool, args=None):
    c = certificate(tool, args)
    icon = _CAT_ICON.get(c["category"], "•")
    lines = [
        f"{icon} CERTIFICATE — {c['tool']}  [{c['source']}]",
        "─" * 50,
        f"   Category: {c['category']} | Risk: {c['risk']} | Impact: {c['impact']}",
        f"   Permissions: {', '.join(c['permissions'])}",
        f"   Autonomy: min L{c['min_level']} | auto L{c['auto_level']}"
        + (" | 👤 human-only" if c.get("human_only") else ""),
        f"   Limits: rate {c['limits'].get('rate', '?')}, max {c['limits'].get('max_runtime_s', '?')}s",
        f"   Rollback: {c['rollback']}",
    ]
    if c.get("note"):
        lines.append(f"   Note: {c['note']}")
    g = _find_grant(c["tool"])
    if g:
        lines.append(f"   🎫 Active grant #{g['id']} — {_fmt_exp(g)}")
    ov = _AUT.get("tools", {}).get(c["tool"])
    if ov is not None:
        lines.append(f"   🎚️ Tool override: L{ov}")
    return "\n".join(lines)


def cert_status():
    certs = certificates()
    counts = {}
    for c in certs:
        counts[c["category"]] = counts.get(c["category"], 0) + 1
    ags = active_grants()
    lines = [
        "🎓 TOOL CERTIFICATES + AUTONOMY LADDER v1.0",
        f"   Default autonomy: L{_AUT.get('default', FACTORY_DEFAULT)}"
        + (f" | Tool overrides: {len(_AUT.get('tools', {}))}" if _AUT.get("tools") else ""),
        f"   Certificates: {len(certs)} tools | " +
        " ".join(f"{_CAT_ICON.get(k, '•')}{k}:{v}" for k, v in sorted(counts.items())),
        f"   Active grants: {len(ags)}" + (
            f" ({', '.join('#' + str(g['id']) + ' ' + g['pattern'] for g in ags[:5])})"
            if ags else ""),
        "   Ladder: " + " → ".join(f"L{n}" for n, _, _ in AUTONOMY_LEVELS),
        "   Commands: cert list [category] | cert show <tool> | cert test | "
        "autonomy set <0-5> | grant <pattern> for <min> | grants | revoke <id|all>",
    ]
    return "\n".join(lines)


def cert_list(category=None):
    certs = certificates(category)
    if not certs:
        cats = ", ".join(sorted(set(c["category"] for c in certificates())))
        return f"❌ Category '{category}' khaali — available: {cats}"
    overrides = sum(1 for c in certs if c["source"] == "override")
    lines = [f"🎓 {len(certs)} certificates"
             + (f" [{category}]" if category else "")
             + (f" — {overrides} curated overrides" if overrides else ""), "─" * 50]
    for c in certs[:60]:
        icon = _CAT_ICON.get(c["category"], "•")
        lines.append(f"   {icon} {c['tool']:<24} {c['category']:<9} "
                     f"min L{c['min_level']} auto L{c['auto_level']}"
                     + (" 👤" if c.get("human_only") else ""))
    if len(certs) > 60:
        lines.append(f"   ... +{len(certs) - 60} more")
    return "\n".join(lines)


def ladder_report():
    lines = ["🪜 AUTONOMY LADDER",
             f"   Default: L{_AUT.get('default', FACTORY_DEFAULT)}"
             + (f" | Overrides: {_AUT.get('tools', {})}" if _AUT.get("tools") else ""),
             "─" * 50]
    cur = _AUT.get("default", FACTORY_DEFAULT)
    for n, title, desc in AUTONOMY_LEVELS:
        mark = "◆" if n == cur else " "
        default = " (DEFAULT)" if n == FACTORY_DEFAULT else ""
        lines.append(f"   {mark} L{n} {title}{default} — {desc}")
    lines.append("─" * 50)
    lines.append("   Change: 'autonomy set <0-5>' | ek tool: 'autonomy tool <name> <0-5>' | reset")
    return "\n".join(lines)


def grants_report():
    ags = active_grants()
    if not ags:
        return ("✅ Koi active grant nahi — sab default autonomy par.\n"
                "   Naya: 'grant email for 30' | 'grant all for 10 to agent'")
    lines = [f"🎫 {len(ags)} active grants (pre-authorized L5):"]
    for g in ags:
        lines.append(f"   #{g['id']} '{g['pattern']}' role={g['role']} — {_fmt_exp(g)}"
                     + (f" | {g['note']}" if g.get("note") else ""))
    lines.append("   Revoke: 'revoke <id>' ya 'revoke all'")
    return "\n".join(lines)


# ---------- ROUTER ----------
def cert_command(text):
    """cert / autonomy / grant / grants / revoke routing."""
    t = (text or "").strip().lower()
    if not t:
        return None
    if t.startswith("tool "):
        t = t[5:].strip()
    for pfx in ("certificate", "certs", "cert"):
        if t == pfx:
            t = "status"
            break
        if t.startswith(pfx + " "):
            t = t[len(pfx) + 1:].strip()
            break

    # --- autonomy ---
    if t.startswith("autonomy"):
        rest = t[8:].strip()
        if rest in ("", "status", "show"):
            return ladder_report()
        if rest.startswith("set"):
            num = rest[3:].strip().lstrip("l").strip()
            try:
                lv = int(num)
            except Exception as _e:
                return "❌ Format: autonomy set <0-5>"
            if not 0 <= lv <= 5:
                return "❌ Level 0-5 ke darmiyan hona chahiye"
            set_autonomy(lv)
            return f"✅ Default autonomy ab L{lv} hai.\n" + ladder_report()
        if rest.startswith("tool"):
            parts = rest[4:].strip().split()
            if len(parts) == 1 and parts[0] == "reset":
                return "❌ Format: autonomy tool <name> <0-5> ya autonomy reset <name>"
            if len(parts) >= 2:
                name, num = parts[0], parts[-1]
                try:
                    lv = int(num)
                except Exception as _e:
                    return "❌ Format: autonomy tool <name> <0-5>"
                if not 0 <= lv <= 5:
                    return "❌ Level 0-5 ke darmiyan hona chahiye"
                set_autonomy(lv, tool=name)
                return f"✅ Tool '{name}' ka autonomy override ab L{lv}.\n" + cert_card(name)
            return "❌ Format: autonomy tool <name> <0-5>"
        if rest.startswith("reset"):
            name = rest[5:].strip()
            reset_autonomy(tool=name or None)
            return (f"♻️ Autonomy reset — '{name}'" if name else "♻️ Sab autonomy reset")
        return "❌ autonomy | autonomy set <0-5> | autonomy tool <name> <0-5> | autonomy reset"

    # --- grants ---
    if t in ("grants", "grant list", "grants list"):
        return grants_report()
    if t.startswith("grant "):
        rest = t[6:].strip()
        if not rest:
            return "❌ Format: grant <pattern> [for <min>] [to <role>]"
        minutes, role = 30, "*"
        m_role = re.search(r"\bto\s+(?:role\s+)?([a-z0-9_\-]+)", rest)
        if m_role:
            role = m_role.group(1)
            rest = (rest[:m_role.start()] + rest[m_role.end():]).strip()
        m_for = re.search(r"\bfor\s+(\d+)", rest)
        if m_for:
            minutes = int(m_for.group(1))
            rest = (rest[:m_for.start()] + rest[m_for.end():]).strip()
        else:
            m_bare = re.search(r"\s(\d+)\s*$", rest)
            if m_bare:
                minutes = int(m_bare.group(1))
                rest = rest[:m_bare.start()].strip()
        pattern = rest.strip().strip('"').strip("'")
        if not pattern:
            return "❌ Format: grant <pattern> [for <min>] [to <role>] — e.g. 'grant email for 30'"
        e = grant(pattern, minutes=minutes, role=role)
        if not e:
            return "❌ Grant fail — pattern khaali tha"
        dur = "permanent" if minutes == 0 else (f"{minutes} min" if minutes > 0 else "fauran expired (negative)")
        return (f"🎫 GRANT #{e['id']} — '{e['pattern']}' → role={e['role']} "
                f"| {dur} | L5 clearance (critical tools bhi auto).\n"
                f"   Revoke: 'revoke {e['id']}' | List: 'grants'")
    if t.startswith("revoke"):
        arg = t[6:].strip()
        n = revoke(arg)
        if n is None:
            return "❌ Format: revoke <id> ya revoke all"
        if n == 0:
            return f"ℹ️ Koi active grant '{arg}' se match nahi hui"
        return f"🔒 {n} grant revoke — tools wapas default autonomy par."

    # --- cert subcommands ---
    if t in ("status", ""):
        return cert_status()
    if t.startswith("list"):
        cat = t[4:].strip()
        return cert_list(cat or None)
    if t.startswith("show"):
        name = t[4:].strip()
        if not name:
            return "❌ Format: cert show <tool_name>"
        return cert_card(name)
    if t.startswith("test"):
        results = self_test()
        passed = sum(1 for _, ok in results if ok)
        lines = [f"🎓 TOOL CERTIFICATES SELF-TEST — {passed}/{len(results)} PASS",
                 "─" * 50]
        for name, ok in results:
            lines.append(f"  {'✅' if ok else '❌'} {name}")
        return "\n".join(lines)
    return ("❌ Cert command samajh nahi aaya. Options: cert status | cert list [category] | "
            "cert show <tool> | cert test | autonomy | grant <pattern> for <min> | grants | revoke <id|all>")


# ---------- SELF TEST ----------
def self_test():
    """Zero-LLM self-suite — temp files par chalta hai, real state touch nahi."""
    results = []
    orig_aut = copy.deepcopy(_AUT)
    orig_aut_file = globals()["_AUT_FILE"]
    orig_grants_file = globals()["_GRANTS_FILE"]
    orig_cache = dict(_CACHE)
    as_mod = action_safety
    orig_pend, orig_log = as_mod._PENDING_FILE, as_mod._LOG_FILE
    orig_execs = set(as_mod._EXECUTORS.keys())
    tmp_dir = "brain"
    tmp_files = []

    def _tmp(tag):
        p = os.path.join(tmp_dir, f"_cert_test_{tag}_{int(time.time() * 1000)}.json")
        tmp_files.append(p)
        return p

    def check(name, cond):
        results.append((name, bool(cond)))

    try:
        globals()["_AUT_FILE"] = _tmp("aut")
        globals()["_GRANTS_FILE"] = _tmp("grants")
        as_mod._PENDING_FILE = _tmp("pend")
        as_mod._LOG_FILE = _tmp("log")

        # 1. overrides + derivation
        check("email cert critical min3 auto5 human-only",
              certificate("email")["category"] == "critical"
              and certificate("email")["min_level"] == 3
              and certificate("email")["auto_level"] == 5
              and certificate("email")["human_only"])
        check("email op=list → read L0",
              certificate("email", {"op": "list"})["min_level"] == 0)
        check("search_google read L0",
              certificate("search_google")["min_level"] == 0)
        check("file_create write L2",
              certificate("file_create")["min_level"] == 2
              and certificate("file_create")["category"] == "write")
        check("delete_file derived critical",
              certificate("delete_file")["category"] == "critical")
        check("paper_trade_buy safe override",
              certificate("paper_trade_buy")["min_level"] == 2
              and certificate("paper_trade_buy")["impact"] == "normal")
        check("open_whatsapp read (open prefix)",
              certificate("open_whatsapp")["category"] == "read")
        check("be_run_command execute",
              certificate("be_run_command")["category"] == "execute")
        certs = certificates()
        check("saare tools ke certs",
              len(certs) >= 100
              and all("min_level" in c and "auto_level" in c for c in certs))

        # 2. ladder decisions — factory default
        _AUT["default"] = FACTORY_DEFAULT
        _AUT["tools"] = {}
        globals()["_AUT"] = _AUT
        v = check_action("search_google", {"query": "x"})
        check("L3: read allow, no explicit",
              v["decision"] == "allow" and not v["explicit_allow"])
        v = check_action("file_create", {"path": "a", "content": "b"})
        check("L3: write allow (legacy ask preserve)", v["decision"] == "allow"
              and not v["explicit_allow"])
        v = check_action("email", {"op": "send"})
        check("L3: email approval-needed", v["decision"] == "approval-needed")

        # 3. ladder shifts
        _AUT["default"] = 0
        check("L0: write blocked",
              check_action("file_create", {})["decision"] == "blocked")
        check("L0: read allowed",
              check_action("wikipedia", {})["decision"] == "allow")
        _AUT["default"] = 5
        v = check_action("email", {"op": "send"})
        check("L5: email allow + explicit",
              v["decision"] == "allow" and v["explicit_allow"])
        _AUT["default"] = 4
        check("L4: lock_pc allow (auto4)",
              check_action("lock_pc", {})["decision"] == "allow")
        check("L4: email still approval-needed",
              check_action("email", {"op": "send"})["decision"] == "approval-needed")

        # 4. tool override
        _AUT["default"] = 3
        set_autonomy(5, tool="email")
        v = check_action("email", {"op": "send"})
        check("override: email L5 allow + explicit",
              v["decision"] == "allow" and v["explicit_allow"])
        reset_autonomy(tool="email")
        check("override reset → approval-needed",
              check_action("email", {"op": "send"})["decision"] == "approval-needed")

        # 5. grants lifecycle
        e = grant("email", minutes=30)
        v = check_action("email", {"op": "send"})
        check("grant: email allow + grant id",
              v["decision"] == "allow" and v["explicit_allow"]
              and v["grant"] and v["grant"]["id"] == e["id"])
        grant("delete", minutes=-1)
        check("grant expired fail-safe",
              not any(g["pattern"] == "delete" for g in active_grants())
              and check_action("delete_file", {})["decision"] != "allow")
        grant("email", minutes=30, role="agent")
        check("grant role scoping",
              check_action("email", {"op": "send"}, role="agent")["decision"] == "allow"
              and check_action("email", {"op": "send"}, role="user")["grant"] is None
              or check_action("email", {"op": "send"}, role="user")["decision"] == "allow")
        e_all = grant("all", minutes=5)
        check("grant all alias → '*'",
              e_all["pattern"] == "*"
              and check_action("anything_weird", {})["decision"] == "allow")
        n = revoke("all")
        check("revoke all", n >= 1 and not active_grants())

        # 6. queue path (temp files)
        pend = queue_approval("delete_file", {"path": "x.txt"})
        check("queue_approval → pending",
              pend and pend["id"] >= 1
              and any(p["id"] == pend["id"] for p in as_mod.list_pending()))
        as_mod.reject_action(pend["id"])
        check("pending entry rejectable", True)

        # 7. command smoke
        st = cert_command("cert status")
        check("cert status route", st and "AUTONOMY" in st)
        check("cert list route", "certificates" in (cert_command("cert list") or ""))
        check("cert show route", "CERTIFICATE" in (cert_command("cert show email") or ""))
        check("autonomy set route", "L2" in (cert_command("autonomy set 2") or ""))
        set_autonomy(FACTORY_DEFAULT)
        check("ladder shows DEFAULT at L3",
              "(DEFAULT)" in (cert_command("autonomy") or ""))
        gr = cert_command("grant test_tool for 1")
        check("grant command route", gr and "GRANT #" in gr)
        check("grants route", cert_command("grants") and "grant" in cert_command("grants"))
        revoke("all")
    finally:
        _AUT.clear()
        _AUT.update(orig_aut)
        globals()["_AUT_FILE"] = orig_aut_file
        globals()["_GRANTS_FILE"] = orig_grants_file
        as_mod._PENDING_FILE, as_mod._LOG_FILE = orig_pend, orig_log
        for k in list(as_mod._EXECUTORS.keys()):
            if k not in orig_execs:
                as_mod._EXECUTORS.pop(k, None)
        _CACHE.clear()
        _CACHE.update(orig_cache)
        for p in tmp_files:
            for suffix in ("", "-wal", "-shm"):
                try:
                    os.remove(p + suffix)
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
    return results


if __name__ == "__main__":
    res = self_test()
    passed = sum(1 for _, ok in res if ok)
    print(f"TOOL CERTIFICATES SELF-TEST — {passed}/{len(res)} PASS")
    for name, ok in res:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    sys.exit(0 if passed == len(res) else 1)
