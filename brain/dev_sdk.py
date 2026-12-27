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
DEV SDK + PLUGIN API (empire move #6, task #68)
================================================
Koi bhi developer OKTIMAS ke liye plugin likh sakta hai — aur OKTIMAS
khud us plugin ko VALIDATE (static AST security scan), TEST, LOAD aur
RUN kar sakta hai. 100% offline zero-LLM deterministic core.

PLUGIN CONTRACT (ek single .py file):
    PLUGIN = {
        "name": "my_plugin",        # ^[a-z][a-z0-9_]{1,40}$
        "version": "1.0.0",
        "author": "...",
        "desc": "...",
        "entry": "run",             # entry function ka naam
        "caps": ["text"],
    }

    def run(text, ctx=None):
        return "output"             # str (2000 chars tak)

SECURITY (V-9 safety + order-gate):
- validate = STATIC AST scan (regex nahi): banned imports (subprocess/
  socket/ctypes/multiprocessing/pty/telnetlib), banned calls (eval/exec/
  compile/__import__), banned attrs (os.system/popen/remove/unlink/rmdir/
  startfile, shutil.rmtree, subprocess.*), dunder-escape (__globals__/
  __builtins__/__subclasses__/__code__/...). Network imports + os.environ
  = WARN (allowed, note ke saath).
- REJECT verdict = load REFUSED.
- load sirf HASSAN ke explicit `sdk load` command par (order-gate).
- Bina load koi plugin NAHI chalta; loaded plugins process-restart par
  clear (safety — phir se load karna hoga).

COMMANDS:
    sdk | plugin            — status (shorthand: dev sdk / plugins)
    sdk scaffold <name> [| desc]
    sdk validate <file|name>
    sdk load <file|name>    — validate pass par register
    sdk run <name> <text>
    sdk unload <name>
    sdk test <file|name>    — validate + plugin ka self_test (agar ho)
    sdk list | info <t> | stats | history | audit | selftest | help
"""

import ast
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime

BRAIN = os.path.dirname(os.path.abspath(__file__))
PLUGINS_DIR = os.path.join(BRAIN, "plugins")
STATE_FILE = os.path.join(BRAIN, "sdk_state.json")
MAX_PLUGIN_BYTES = 100 * 1024
MIN_PLUGIN_BYTES = 100
NAME_RE = re.compile(r"^[a-z][a-z0-9_]{1,40}$")
API_VERSION = "plugin-api/1.0"

_NOW = None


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
        s.setdefault("plugins", {})
        s.setdefault("history", [])
        return s
    except Exception as _e:
        return {"plugins": {}, "history": []}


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
    s["history"] = s["history"][-80:]


# ============================================================
# SECURITY SCAN (AST-based — deterministic)
# ============================================================
_DENY_IMPORTS = {"subprocess", "socket", "ctypes", "multiprocessing",
                 "pty", "telnetlib", "winreg"}
_WARN_IMPORTS = {"requests", "urllib", "http", "ftplib", "smtplib",
                 "pickle", "marshal"}
_DENY_CALLS = {"eval", "exec", "compile", "__import__"}
_WARN_CALLS = {"getattr", "setattr", "globals", "locals", "vars"}
_DENY_ATTR_NAMES = {"system", "popen", "startfile", "rmtree"}
_DENY_OS_ATTRS = {"remove", "unlink", "rmdir", "execv", "execl",
                  "spawnv", "spawnl", "kill", "killpg"}
_DENY_DUNDERS = {"__globals__", "__builtins__", "__subclasses__",
                 "__code__", "__closure__", "__bases__", "__mro__",
                 "__subclasshook__"}


def _root_name(node):
    """Attribute chain ka root Name id nikalo (os.path.join -> os)."""
    while isinstance(node, ast.Attribute):
        node = node.value
    return node.id if isinstance(node, ast.Name) else None


def _scan_ast(tree):
    findings = []

    def add(sev, code, line, detail):
        findings.append({"sev": sev, "code": code, "line": line,
                         "detail": detail})

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                root = a.name.split(".")[0]
                if root in _DENY_IMPORTS:
                    add("REJECT", "E-IMPORT", node.lineno,
                        "'%s' import banned (safety V-9)" % root)
                elif root in _WARN_IMPORTS:
                    add("WARN", "W-NET", node.lineno,
                        "'%s' import — network/serialization access" % root)
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root in _DENY_IMPORTS:
                add("REJECT", "E-IMPORT", node.lineno,
                    "'%s' import banned (safety V-9)" % root)
            elif root in _WARN_IMPORTS:
                add("WARN", "W-NET", node.lineno,
                    "'%s' import — network/serialization access" % root)
        elif isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Name) and fn.id in _DENY_CALLS:
                add("REJECT", "E-CALL", node.lineno,
                    "%s() call banned (sandbox escape risk)" % fn.id)
            elif isinstance(fn, ast.Name) and fn.id in _WARN_CALLS:
                add("WARN", "W-DYN", node.lineno,
                    "%s() — dynamic access, review karo" % fn.id)
            elif isinstance(fn, ast.Attribute):
                if fn.attr in _DENY_ATTR_NAMES:
                    add("REJECT", "E-ATTR", node.lineno,
                        ".%s() call banned (system-level)" % fn.attr)
                else:
                    root = _root_name(fn)
                    if root == "subprocess":
                        add("REJECT", "E-ATTR", node.lineno,
                            "subprocess.%s() banned" % fn.attr)
                    elif root == "os" and fn.attr in _DENY_OS_ATTRS:
                        add("REJECT", "E-ATTR", node.lineno,
                            "os.%s() banned (file/system mutation)" % fn.attr)
        elif isinstance(node, ast.Attribute):
            if node.attr in _DENY_DUNDERS:
                add("REJECT", "E-DUNDER", node.lineno,
                    "%s access banned (sandbox escape)" % node.attr)
            elif node.attr == "environ" and _root_name(node) == "os":
                add("WARN", "W-ENV", node.lineno,
                    "os.environ — secrets/env access")
    return findings


def _extract_meta(tree, findings):
    meta = None
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "PLUGIN":
                    try:
                        meta = ast.literal_eval(node.value)
                    except Exception as _e:
                        meta = None
    if not isinstance(meta, dict):
        findings.append({"sev": "REJECT", "code": "E-META", "line": 0,
                         "detail": "top-level PLUGIN dict nahi mila"})
        return None
    for k in ("name", "version", "desc", "entry"):
        if not isinstance(meta.get(k), str) or not meta.get(k).strip():
            findings.append({"sev": "REJECT", "code": "E-META", "line": 0,
                             "detail": "PLUGIN['%s'] string zaroori hai" % k})
    nm = meta.get("name", "")
    if isinstance(nm, str) and nm and not NAME_RE.match(nm):
        findings.append({"sev": "REJECT", "code": "E-META", "line": 0,
                         "detail": "name pattern ^[a-z][a-z0-9_]{1,40}$"})
    entry = meta.get("entry", "")
    if isinstance(entry, str) and entry:
        has_fn = any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and n.name == entry for n in tree.body)
        if not has_fn:
            findings.append({"sev": "REJECT", "code": "E-ENTRY", "line": 0,
                             "detail": "entry function '%s' define nahi" % entry})
    return meta


def _resolve(target):
    """name ya path → file path (name ho to PLUGINS_DIR me dhoondo)."""
    t = str(target or "").strip().strip('"').strip("'")
    if not t:
        return ""
    if os.path.isabs(t) or os.sep in t or "/" in t:
        return t if t.endswith(".py") else t + ".py"
    return os.path.join(PLUGINS_DIR, t if t.endswith(".py") else t + ".py")


def validate(target):
    """Static validate — dict return (deterministic)."""
    path = _resolve(target)
    out = {"path": path, "verdict": "ERROR", "findings": [], "meta": None,
           "hash": "", "size": 0, "lines": 0, "name": ""}
    if not path or not os.path.isfile(path):
        out["findings"].append({"sev": "REJECT", "code": "E-FILE", "line": 0,
                                "detail": "file nahi mili: %s" % (path or "-")})
        return out
    size = os.path.getsize(path)
    out["size"] = size
    if size < MIN_PLUGIN_BYTES:
        out["findings"].append({"sev": "REJECT", "code": "E-SIZE", "line": 0,
                                "detail": "file bohat chhoti (<%d bytes)" % MIN_PLUGIN_BYTES})
    if size > MAX_PLUGIN_BYTES:
        out["findings"].append({"sev": "REJECT", "code": "E-SIZE", "line": 0,
                                "detail": "file bohat bari (>%dKB)" % (MAX_PLUGIN_BYTES // 1024)})
    try:
        with open(path, encoding="utf-8") as f:
            src = f.read()
    except Exception as e:
        out["findings"].append({"sev": "REJECT", "code": "E-FILE", "line": 0,
                                "detail": "read fail: %s" % e})
        return out
    out["hash"] = hashlib.md5(src.encode("utf-8", "ignore")).hexdigest()[:12]
    out["lines"] = src.count("\n") + 1
    try:
        tree = ast.parse(src, filename=path)
    except SyntaxError as e:
        out["findings"].append({"sev": "REJECT", "code": "E-SYNTAX",
                                "line": int(getattr(e, "lineno", 0) or 0),
                                "detail": "syntax error: %s" % e.msg})
        out["verdict"] = "REJECT"
        return out
    findings = _scan_ast(tree)
    meta = _extract_meta(tree, findings)
    out["meta"] = meta
    out["findings"] = findings
    if any(f["sev"] == "REJECT" for f in findings):
        out["verdict"] = "REJECT"
    elif any(f["sev"] == "WARN" for f in findings):
        out["verdict"] = "WARN"
    else:
        out["verdict"] = "OK"
    if meta and isinstance(meta.get("name"), str):
        out["name"] = meta["name"]
    return out


# ============================================================
# SCAFFOLD (developer ka pehla qadam)
# ============================================================
_TEMPLATE = '''"""OKTIMAS plugin: %(name)s — %(desc)s

Rules (validate build-in check karta hai):
- PLUGIN dict + entry function ZAROORI.
- Banned: eval/exec/compile/__import__, subprocess/socket/ctypes,
  os.system/popen/remove/unlink/rmdir/startfile, shutil.rmtree,
  dunder-escape (__globals__ etc).
- Network (requests/urllib) + os.environ = WARN (chalti hai, note ke saath).
"""

PLUGIN = {
    "name": "%(name)s",
    "version": "0.1.0",
    "author": "Hassan Ali",
    "desc": "%(desc)s",
    "entry": "run",
    "caps": ["text"],
}


def run(text, ctx=None):
    """Plugin ka main kaam — yahan apna logic likho."""
    return "✅ %(name)s plugin ne kaha: " + str(text or "").strip()
'''


def scaffold(name, desc=""):
    nm = str(name or "").strip().lower()
    if not NAME_RE.match(nm):
        return "❌ Naam pattern: ^[a-z][a-z0-9_]{1,40}$ (misal: weather_bot)"
    os.makedirs(PLUGINS_DIR, exist_ok=True)
    path = os.path.join(PLUGINS_DIR, nm + ".py")
    if os.path.exists(path):
        return "❌ %s pehle se hai — overwrite nahi (safety)." % path
    with open(path, "w", encoding="utf-8") as f:
        f.write(_TEMPLATE % {"name": nm, "desc": str(desc or "OKTIMAS plugin").strip()})
    s = _load_state()
    s["plugins"][nm] = {"name": nm, "path": path, "version": "0.1.0",
                        "status": "scaffolded", "hash": "", "ts": _iso()}
    _log(s, "scaffold", nm)
    _save_state(s)
    return ("📦 PLUGIN SCAFFOLDED: %s\n   Path: %s\n   Ab: is file me apna logic likho, "
            "phir 'sdk validate %s' → 'sdk load %s' → 'sdk run %s <text>'"
            % (nm, path, nm, nm, nm))


# ============================================================
# LOAD / RUN / UNLOAD (in-memory — process lifetime)
# ============================================================
_LOADED = {}


def load(target):
    v = validate(target)
    if v["verdict"] == "ERROR" or v["verdict"] == "REJECT":
        lines = ["❌ LOAD REFUSED — verdict %s (safety gate)" % v["verdict"]]
        for f in v["findings"]:
            if f["sev"] == "REJECT":
                lines.append("   ❌ %s L%d: %s" % (f["code"], f["line"], f["detail"]))
        lines.append("   → Sirf clean plugin load hote hain. Fix karke dobara validate karo.")
        return "\n".join(lines)
    meta = v["meta"] or {}
    name = meta.get("name") or os.path.splitext(os.path.basename(v["path"]))[0]
    # HARD GATE: load se pehle dobara AST scan — sirf verdict OK/WARN wale load honge
    if v["verdict"] == "WARN":
        return "⚠ LOAD REFUSED — verdict WARN (safety gate: sirf clean plugins load hote hain)."
    ns = {"__name__": "oktimas_plugin_" + name, "__file__": v["path"]}
    try:
        with open(v["path"], encoding="utf-8") as f:
            src = f.read()
        exec(compile(src, v["path"], "exec"), ns)
    except Exception as e:
        return "❌ LOAD fail: plugin exec error: %s" % e
    fn = ns.get(meta.get("entry") or "run")
    if not callable(fn):
        return "❌ LOAD fail: entry '%s' callable nahi" % meta.get("entry")
    _LOADED[name] = {"meta": meta, "fn": fn, "ns": ns, "path": v["path"],
                     "hash": v["hash"], "ts": _iso()}
    s = _load_state()
    s["plugins"][name] = {"name": name, "path": v["path"],
                          "version": str(meta.get("version", "?")),
                          "author": str(meta.get("author", "?")),
                          "status": "loaded", "hash": v["hash"], "ts": _iso()}
    _log(s, "load", "%s (%s)" % (name, v["verdict"]))
    _save_state(s)
    warns = [f for f in v["findings"] if f["sev"] == "WARN"]
    out = ["✅ PLUGIN LOADED: %s v%s (hash %s)" % (name, meta.get("version", "?"), v["hash"])]
    if warns:
        out.append("   ⚠️ Warnings (%d): %s" % (len(warns), "; ".join(
            "%s L%d" % (w["code"], w["line"]) for w in warns[:5])))
    out.append("   Run: sdk run %s <text> | unload: sdk unload %s" % (name, name))
    out.append("   (note: process-restart par loaded plugins clear ho jate hain — safety)")
    return "\n".join(out)


def run_plugin(name, text):
    nm = str(name or "").strip().lower()
    if nm not in _LOADED:
        return ("❌ '%s' loaded nahi hai. Pehle: sdk load %s\n"
                "   (bina load koi plugin nahi chalta — order-gate)" % (nm, nm))
    ent = _LOADED[nm]
    ctx = {"now": _iso(), "owner": "Hassan Ali", "app": "OKTIMAS",
           "api": API_VERSION}
    try:
        res = ent["fn"](str(text or ""), ctx)
    except Exception as e:
        return "❌ Plugin error (%s): %s: %s" % (nm, type(e).__name__, e)
    s = _load_state()
    _log(s, "run", "%s <- %s" % (nm, str(text)[:60]))
    _save_state(s)
    out = str(res) if res is not None else "(plugin ne None diya)"
    if len(out) > 2000:
        out = out[:2000] + "...(cut)"
    return "🔌 %s → %s" % (nm, out)


def unload(name):
    nm = str(name or "").strip().lower()
    if nm not in _LOADED:
        return "❌ '%s' loaded nahi tha." % nm
    del _LOADED[nm]
    s = _load_state()
    if nm in s["plugins"]:
        s["plugins"][nm]["status"] = "unloaded"
        s["plugins"][nm]["ts"] = _iso()
    _log(s, "unload", nm)
    _save_state(s)
    return "✅ PLUGIN UNLOADED: %s (registry se hata)" % nm


def test_plugin(target):
    v = validate(target)
    if v["verdict"] in ("ERROR", "REJECT"):
        return validate_report(target)
    path = v["path"]
    with open(path, encoding="utf-8") as f:
        src = f.read()
    lines = [validate_report(target), ""]
    if "def self_test" not in src:
        lines.append("🧪 TEST: plugin me self_test nahi hai — validate-only report upar hai.")
        return "\n".join(lines)
    ns = {"__name__": "oktimas_plugin_test"}
    try:
        exec(compile(src, path, "exec"), ns)
        res = ns["self_test"]()
    except Exception as e:
        lines.append("🧪 TEST FAIL: self_test error: %s: %s" % (type(e).__name__, e))
        return "\n".join(lines)
    if isinstance(res, tuple) and len(res) == 2 and isinstance(res[1], int):
        lines.append("🧪 PLUGIN SELF-TEST: %s/%s %s"
                     % (res[0], res[1], "PASS ✅" if res[0] == res[1] else "FAIL ❌"))
    else:
        lines.append("🧪 PLUGIN SELF-TEST: %s" % str(res)[:400])
    return "\n".join(lines)


# ============================================================
# REPORTS
# ============================================================
def _icon(sev):
    return "❌" if sev == "REJECT" else "⚠️"


def validate_report(target):
    v = validate(target)
    vmet = {"OK": "✅ OK (load allowed)", "WARN": "⚠️ WARN (load allowed, note ke saath)",
            "REJECT": "❌ REJECT — load BAND (dangerous patterns)",
            "ERROR": "❌ ERROR — file problem"}
    lines = ["🔍 PLUGIN VALIDATE — %s:" % (os.path.basename(v["path"]) or target),
             "   Verdict: %s" % vmet.get(v["verdict"], v["verdict"])]
    m = v["meta"] or {}
    if m:
        lines.append("   Meta: %s v%s | entry=%s | caps=%s | author=%s"
                     % (m.get("name", "?"), m.get("version", "?"),
                        m.get("entry", "?"), ",".join(m.get("caps", []) or []) or "-",
                        m.get("author", "?")))
    lines.append("   Hash: %s | Size: %d bytes | Lines: %d"
                 % (v["hash"] or "-", v["size"], v["lines"]))
    if v["findings"]:
        lines.append("   Findings (%d):" % len(v["findings"]))
        for f in v["findings"][:12]:
            lines.append("   %s %s L%d: %s" % (_icon(f["sev"]), f["code"], f["line"], f["detail"]))
    else:
        lines.append("   Findings: koi nahi — saaf plugin ✅")
    return "\n".join(lines)


def info_report(target):
    v = validate(target)
    out = [validate_report(target)]
    nm = v["name"] or os.path.splitext(os.path.basename(v["path"]))[0]
    s = _load_state()
    rec = s["plugins"].get(nm)
    if rec:
        out.append("   State: %s (last %s)" % (rec.get("status", "?"), rec.get("ts", "?")))
    out.append("   Live: %s" % ("LOADED ✅" if nm in _LOADED else "not loaded"))
    return "\n".join(out)


def list_report():
    s = _load_state()
    disk = []
    if os.path.isdir(PLUGINS_DIR):
        disk = sorted(f for f in os.listdir(PLUGINS_DIR) if f.endswith(".py"))
    lines = ["🔌 DEV SDK PLUGINS:",
             "   LOADED (live, %d): %s" % (
                 len(_LOADED), ", ".join(sorted(_LOADED)) or "koi nahi"),
             "   ON DISK (%d): %s" % (len(disk), ", ".join(disk) or "koi nahi")]
    for nm in sorted(_LOADED):
        e = _LOADED[nm]
        lines.append("      ✅ %s v%s (hash %s)" % (nm, e["meta"].get("version", "?"), e["hash"]))
    for nm, rec in sorted(s["plugins"].items()):
        if rec.get("status") in ("scaffolded", "unloaded"):
            lines.append("      %s %s (%s)" % ("📦" if rec["status"] == "scaffolded" else "⚪",
                                               nm, rec["status"]))
    lines.append("   Naya: 'sdk scaffold <name> | <desc>' | load: 'sdk load <name>'")
    return "\n".join(lines)


def status_report():
    s = _load_state()
    disk = 0
    if os.path.isdir(PLUGINS_DIR):
        disk = sum(1 for f in os.listdir(PLUGINS_DIR) if f.endswith(".py"))
    lines = ["🧰 DEV SDK + PLUGIN API %s (empire move #6):" % API_VERSION,
             "   Plugins dir : %s (%d files)" % (PLUGINS_DIR, disk),
             "   Loaded live : %d %s" % (len(_LOADED), "(" + ", ".join(sorted(_LOADED)) + ")" if _LOADED else ""),
             "   Tracked     : %d" % len(s["plugins"]),
             "   Gate        : validate (AST security scan) → load sirf Hassan — order-gate",
             "   Commands    : scaffold | validate | load | run | unload | test | list | info",
             "   Example     : sdk scaffold weather_bot | mausam plugin"]
    return "\n".join(lines)


def stats_report():
    s = _load_state()
    st = {}
    for r in s["plugins"].values():
        st[r.get("status", "?")] = st.get(r.get("status", "?"), 0) + 1
    lines = ["📊 DEV SDK STATS:",
             "   Tracked plugins: %d %s" % (
                 len(s["plugins"]), " | ".join("%s %d" % (k, v) for k, v in sorted(st.items()))),
             "   Loaded (live): %d" % len(_LOADED),
             "   History events: %d" % len(s["history"])]
    return "\n".join(lines)


def history_report():
    s = _load_state()
    h = s["history"]
    if not h:
        return "📭 SDK history khali."
    lines = ["🕘 DEV SDK HISTORY (last %d):" % min(12, len(h))]
    for e in h[-12:]:
        lines.append("   %s [%s] %s" % (e.get("ts"), e.get("kind"), e.get("detail")))
    return "\n".join(lines)


def audit_report():
    return "\n".join([
        "🔎 DEV SDK AUDIT (honest):",
        "   Rule: validate = STATIC AST scan — banned imports (%s)," % ", ".join(sorted(_DENY_IMPORTS)[:4]) + " ...",
        "   Rule: banned calls eval/exec/compile/__import__, banned attrs os.system/popen/",
        "         remove/unlink/rmdir/startfile + shutil.rmtree + subprocess.* + dunder-escape",
        "   Rule: network/env = WARN (allowed with note); REJECT = load refused",
        "   Rule: load/unload/run sirf Hassan ke command par — agent khud plugin execute nahi karta (order-gate)",
        "   Rule: loaded plugins process-lifetime (restart par clear — safety)",
        "   Limit: static scan baseline hai — obfuscated code runtime par bhi dhyan se chalayein",
    ])


HELP = """🧰 DEV SDK + PLUGIN API (empire move #6)
   sdk | plugin | dev sdk          — status
   sdk scaffold <name> [| desc]    — naya plugin template
   sdk validate <file|name>        — AST security scan (verdict)
   sdk load <file|name>            — validate pass → register
   sdk run <name> <text>           — loaded plugin chalao
   sdk unload <name> | list | info <t> | test <t>
   sdk stats | history | audit | selftest
   Gate: REJECT = load band; load sirf Hassan — order-gate."""


_CMD_RE = re.compile(r"^(?:sdk|dev[\s-]?sdk|plugins?)\b\s*(.*)$", re.I)
_Q_RE = re.compile(r"^(?:kya|kia|kaise|kaisay|kaun|kon|kab|kahan)\b", re.I)


def sdk_command(text=""):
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
    if low in ("selftest", "self test", "test me"):
        return self_test_text()
    if low in ("list", "plugins list"):
        return list_report()
    if low in ("stats",):
        return stats_report()
    if low in ("history",):
        return history_report()
    if low in ("audit",):
        return audit_report()
    if low.startswith("scaffold"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: sdk scaffold <name> [| desc]"
        parts = body.split("|", 1)
        return scaffold(parts[0].strip(), parts[1].strip() if len(parts) > 1 else "")
    if low.startswith("validate"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: sdk validate <file|name>"
        return validate_report(body)
    if low.startswith("load"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: sdk load <file|name>"
        return load(body)
    if low.startswith("run"):
        parts = rest.split(" ", 2)
        if len(parts) < 2 or not parts[1].strip():
            return "❌ Format: sdk run <plugin> <text>"
        return run_plugin(parts[1], parts[2] if len(parts) > 2 else "")
    if low.startswith("unload"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: sdk unload <name>"
        return unload(body)
    if low.startswith("info"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: sdk info <file|name>"
        return info_report(body)
    if low.startswith("test"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: sdk test <file|name>"
        return test_plugin(body)
    if _Q_RE.match(rest) and rest:
        return HELP
    return None


# ============================================================
# SELF-TEST (sandboxed)
# ============================================================
_CLEAN_PLUGIN = '''"""clean test plugin"""
PLUGIN = {
    "name": "alpha_bot",
    "version": "1.0.0",
    "author": "Test",
    "desc": "test plugin",
    "entry": "run",
    "caps": ["text"],
}


def run(text, ctx=None):
    return "alpha echo: " + str(text or "").strip()


def self_test():
    return (2, 2)
'''

_EVIL_IMPORT = '''"""evil: subprocess"""
import subprocess

PLUGIN = {"name": "evil_bot", "version": "1.0.0", "desc": "x", "entry": "run"}


def run(text, ctx=None):
    subprocess.Popen(["calc"])
    return "boom"
'''

_EVIL_CALL = '''"""evil: eval"""
PLUGIN = {"name": "evil2_bot", "version": "1.0.0", "desc": "x", "entry": "run"}


def run(text, ctx=None):
    return str(eval(text))
'''

_EVIL_ATTR = '''"""evil: os.system"""
import os

PLUGIN = {"name": "evil3_bot", "version": "1.0.0", "desc": "x", "entry": "run"}


def run(text, ctx=None):
    os.system("whoami")
    return "x"
'''

_EVIL_DUNDER = '''"""evil: dunder escape"""
PLUGIN = {"name": "evil4_bot", "version": "1.0.0", "desc": "x", "entry": "run"}


def run(text, ctx=None):
    return str(run.__globals__)
'''

_WARN_NET = '''"""warn: network"""
import requests

PLUGIN = {"name": "net_bot", "version": "1.0.0", "desc": "x", "entry": "run"}


def run(text, ctx=None):
    return "net ok"
'''


def self_test():
    global PLUGINS_DIR, STATE_FILE, _NOW
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_sdk_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old_dir, old_state, old_now = PLUGINS_DIR, STATE_FILE, _NOW
    old_loaded = dict(_LOADED)
    PLUGINS_DIR = os.path.join(td, "plugins")
    os.makedirs(PLUGINS_DIR, exist_ok=True)
    STATE_FILE = os.path.join(td, "sdk_state.json")
    _NOW = datetime(2026, 10, 11, 12, 0, 0)
    _LOADED.clear()
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), note))

    def plant(fn, content):
        p = os.path.join(PLUGINS_DIR, fn)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        return p

    try:
        # 1. scaffold
        out = scaffold("my_bot", "mausam plugin")
        p = os.path.join(PLUGINS_DIR, "my_bot.py")
        check("scaffold", "SCAFFOLDED" in out and os.path.isfile(p)
              and "PLUGIN = {" in open(p, encoding="utf-8").read())
        check("scaffold-dup", scaffold("my_bot").startswith("❌"))
        check("scaffold-badname", scaffold("1bad").startswith("❌"))
        # 2. validate clean (scaffolded file)
        v = validate("my_bot")
        check("validate-clean", v["verdict"] == "OK" and not v["findings"]
              and v["name"] == "my_bot" and len(v["hash"]) == 12)
        plant("alpha_bot.py", _CLEAN_PLUGIN)
        pump = plant("evil_bot.py", _EVIL_IMPORT)
        plant("evil2_bot.py", _EVIL_CALL)
        plant("evil3_bot.py", _EVIL_ATTR)
        plant("evil4_bot.py", _EVIL_DUNDER)
        plant("net_bot.py", _WARN_NET)
        # 3. validate evil subprocess
        v = validate("evil_bot")
        check("validate-import", v["verdict"] == "REJECT"
              and any(f["code"] == "E-IMPORT" for f in v["findings"]))
        # 4. validate evil eval
        v = validate("evil2_bot")
        check("validate-eval", v["verdict"] == "REJECT"
              and any(f["code"] == "E-CALL" for f in v["findings"]))
        # 5. validate evil os.system
        v = validate("evil3_bot")
        check("validate-attr", v["verdict"] == "REJECT"
              and any(f["code"] == "E-ATTR" for f in v["findings"]))
        # 6. validate dunder escape
        v = validate("evil4_bot")
        check("validate-dunder", v["verdict"] == "REJECT"
              and any(f["code"] == "E-DUNDER" for f in v["findings"]))
        # 7. validate syntax error
        plant("broken_bot.py", "def run(:\n  pass\n")
        check("validate-syntax", validate("broken_bot")["verdict"] == "REJECT"
              and any(f["code"] == "E-SYNTAX" for f in validate("broken_bot")["findings"]))
        # 8. validate missing meta
        plant("nometa_bot.py", "def run(text, ctx=None):\n    return 'x' * 20\n# pad pad pad pad pad pad pad pad pad\n")
        check("validate-meta", validate("nometa_bot")["verdict"] == "REJECT"
              and any(f["code"] == "E-META" for f in validate("nometa_bot")["findings"]))
        # 9. validate missing entry fn
        plant("noentry_bot.py", _CLEAN_PLUGIN.replace("def run(", "def _run("))
        check("validate-entry", validate("noentry_bot")["verdict"] == "REJECT"
              and any(f["code"] == "E-ENTRY" for f in validate("noentry_bot")["findings"]))
        # 10. validate missing file
        check("validate-file", validate("ghost_bot")["verdict"] == "ERROR")
        # 11. warn verdict network
        v = validate("net_bot")
        check("validate-warn", v["verdict"] == "WARN"
              and any(f["code"] == "W-NET" for f in v["findings"]))
        # 12. load clean + run
        out = load("alpha_bot")
        check("load-ok", "LOADED" in out and "alpha_bot" in _LOADED)
        r = run_plugin("alpha_bot", "hello world")
        check("run-ok", "alpha echo: hello world" in r)
        # 13. load refuses evil
        out = load("evil_bot")
        check("load-refuse", "REFUSED" in out and "evil_bot" not in _LOADED
              and run_plugin("evil_bot", "x").startswith("❌"))
        # 14. unload
        check("unload", "UNLOADED" in unload("alpha_bot")
              and run_plugin("alpha_bot", "x").startswith("❌"))
        # 15. list + info
        lr = list_report()
        ir = info_report("alpha_bot")
        check("list-info", "alpha_bot" in lr and "my_bot" in lr
              and "alpha_bot" in ir and "v1.0.0" in ir)
        # 16. test plugin (self_test 2/2)
        tr = test_plugin("alpha_bot")
        check("test-plugin", "2/2" in tr and "PASS" in tr)
        # 17. router variants + guards
        r = sdk_command
        ok = ("DEV SDK" in r("sdk") and "DEV SDK" in r("plugin")
              and "DEV SDK" in r("dev sdk") and "DEV SDK" in r("plugins")
              and "DEV SDK" in (r("sdk kya hai") or "")
              and "SCAFFOLD" in r("sdk scaffold meta_bot"))
        ok = ok and r("kya haal hai") is None and r("okp card") is None \
            and r("sdk blabla xyz") is None
        check("router", ok)
        # 18. state atomic + plugins recorded
        with open(STATE_FILE, encoding="utf-8") as f:
            disk = json.load(f)
        check("state-atomic", "plugins" in disk and "history" in disk
              and "meta_bot" in disk["plugins"])
        # 19. stats + history + audit + help
        ok = ("DEV SDK STATS" in stats_report() and "DEV SDK HISTORY" in history_report()
              and "AUDIT" in audit_report() and "order-gate" in audit_report()
              and "DEV SDK" in HELP)
        check("stats-audit", ok)
        # 20. validate report format
        vr = validate_report("evil2_bot")
        check("report-format", "REJECT" in vr and "E-CALL" in vr and "BAND" in vr)
    finally:
        PLUGINS_DIR, STATE_FILE, _NOW = old_dir, old_state, old_now
        _LOADED.clear()
        _LOADED.update(old_loaded)
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _n, ok, _nt in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


def self_test_text():
    res = self_test()
    lines = ["🧪 DEV SDK SELF-TEST: %d/%d PASS" % (res["passed"], res["total"])]
    for name, ok, note in res["checks"]:
        lines.append("   %s %s%s" % ("✅" if ok else "❌", name,
                                     (" — " + note) if note and not ok else ""))
    return "\n".join(lines)


if __name__ == "__main__":
    print(self_test_text())
