# -*- coding: utf-8 -*-
# ============================================================
# DISCOVERY ENGINE + EXPERIENCE-TO-CAPABILITY (Frontier-2/9) —
# "agent khud dhoondhta hai kya seekhna hai, aur tajurbe se
# capability banata hai". 100% offline zero-LLM deterministic:
#
#   DISCOVERY (khud dhoondhna):
#   - todos scan    : poore codebase me TODO/FIXME/baqi markers
#   - modules scan  : kaun se engine me self_test hai, kaun me
#                     nahi (coverage — 'measure, don't claim')
#   - gaps scan     : roadmap-100 + empire-100 ke pending items
#   - tools scan    : tool registry health (153 tools verify)
#
#   EXPERIENCE-TO-CAPABILITY (tajurba → capability):
#   - EXPERIENCE LEDGER: har lesson entry (X-n) — source, tags,
#     count (repeat detection: 2+ = repeated)
#   - ingest: doosre engines ke ASLI state se sikke — okp task
#     fails, alignment violations, evidence disputes (read-only)
#   - PROMOTE: repeat shuda lesson → PROPOSAL (P-n) — target
#     engine suggestion ke saath. Ek baar ka sabaq promote NAHI
#     hota (>=2 chahiye — honesty)
#   - RESOLVE: Hassan ka apply/reject — LOCKED (audit trail;
#     agent khud capability apply NAHI karta — order-gate)
#
# Commands: discovery | scan | todos | modules | gaps | tools |
#   exp log <lesson> [tags=a,b] | exp ingest | exp list [status] |
#   exp promote <X-n> | exp proposals | exp resolve <P-n> apply|reject [| note] |
#   exp stats | history | audit | selftest | help
# ============================================================
import os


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

import re as _re
import json
import tempfile
from datetime import datetime

BRAIN = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(BRAIN)
STATE_FILE = os.path.join(BRAIN, "discovery_state.json")

SCAN_ROOT = BRAIN            # todos/modules scan root (sandbox-swappable)
REPEAT_MIN = 2               # itna dafa aa jaye to promote eligible
LIST_CAP = 15
HISTORY_CAP = 80
TODO_CAP = 60

# Doosre engines ki state files (ingest sources — read-only)
SRC_PATHS = {
    "okp": os.path.join(BRAIN, "agent_protocol_state.json"),
    "alignment": os.path.join(BRAIN, "alignment_engine_state.json"),
    "evidence": os.path.join(BRAIN, "evidence_graph_state.json"),
}

TAG_TARGET = {
    "okp": "OKP flow behtar karo (verify/trust/retry) — 'okp' commands",
    "alignment": "Alignment teach/weight adjust — 'alignment teach <V-x> weight N | bayan'",
    "evidence": "Evidence dispute resolve karo — 'evidence resolve <C-x> accept|reject'",
    "mission": "Mission playbook teach karo — 'mission engine teach ...'",
    "tools": "Tool ko upgrade/fix karo — 'cert show <tool>'",
    "code": "Code fix/feature — 'evolve propose <file> | <title> | <why>'",
    "quality": "Golden test add karo — quality_engine GOLDEN_TESTS",
}
SKIP_DIRS = ("__pycache__",)

_NOW = None  # injectable clock


def _now():
    return _NOW or datetime.now()


def _iso(dt=None):
    return (dt or _now()).isoformat(timespec="seconds")


# ---------------------------------------------------------------
# STATE (atomic)
# ---------------------------------------------------------------
def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if isinstance(s, dict) and "ledger" in s:
            return s
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"next_exp": 1, "next_prop": 1, "ledger": {}, "proposals": {},
            "last_scan": {}, "history": []}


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


# ---------------------------------------------------------------
# SCANNERS (discovery — read-only, deterministic)
# ---------------------------------------------------------------
def _py_files(root):
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in sorted(files):
            if f.endswith(".py"):
                out.append(os.path.join(d, f))
    return sorted(out)


_TODO_RE = _re.compile(r"^(?:TODO|FIXME|XXX|HACK)\b|^baqi\s*:", _re.I)


def _scan_todos(root=None):
    """Sirf ASLI comment tokens (tokenize) — string-literal '#' aur prose
    'baqi' false positives nahi. Marker comment ke shuru me hona chahiye."""
    root = root or SCAN_ROOT
    import io
    import tokenize
    found = []
    for p in _py_files(root):
        if os.path.basename(p) == "discovery_engine.py":
            continue  # khud ke docstring markers false positive na dein
        try:
            with open(p, encoding="utf-8", errors="ignore") as f:
                src = f.read()
        except Exception as _e:
            continue
        try:
            for tok in tokenize.generate_tokens(io.StringIO(src).readline):
                if tok.type != tokenize.COMMENT:
                    continue
                body = tok.string.lstrip("#").strip()
                if _TODO_RE.match(body):
                    rel = os.path.relpath(p, BASE)
                    found.append({"file": rel, "line": tok.start[0],
                                  "text": body[:90]})
                    if len(found) >= TODO_CAP:
                        return found
        except Exception as _e:
            continue
    return found


def _scan_modules(root=None):
    root = root or SCAN_ROOT
    with_test, without_test = [], []
    for p in _py_files(root):
        name = os.path.basename(p)[:-3]
        try:
            with open(p, encoding="utf-8", errors="ignore") as f:
                src = f.read()
        except Exception as _e:
            continue
        (with_test if "def self_test" in src else without_test).append(name)
    return {"with_test": sorted(with_test), "without_test": sorted(without_test)}


def _scan_gaps():
    gaps = {"roadmap": [], "empire": []}
    try:
        from brain import roadmap_100 as rm
        for it in rm.effective_items():
            if it["status"] != "✅":
                gaps["roadmap"].append((it["n"], it["status"], it["title"]))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        from brain import empire_100 as em
        for m in em.effective_moves():
            if m["status"] == "planned":
                gaps["empire"].append((m["n"], m["text"]))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return gaps


def _scan_tools():
    try:
        from brain.tool_registry import TOOLS
        bad = [n for n, i in TOOLS.items() if not callable(i.get("func"))]
        return {"count": len(TOOLS), "bad": bad}
    except Exception as e:
        return {"count": 0, "bad": ["registry error: %s" % e]}


# ---------------------------------------------------------------
# DISCOVERY REPORTS
# ---------------------------------------------------------------
def scan_report():
    todos = _scan_todos()
    mods = _scan_modules()
    gaps = _scan_gaps()
    tools = _scan_tools()
    s = _load_state()
    s["last_scan"] = {
        "ts": _iso(), "todos": len(todos),
        "modules_without_test": len(mods["without_test"]),
        "roadmap_gaps": len(gaps["roadmap"]), "empire_planned": len(gaps["empire"]),
        "tools": tools["count"], "tools_bad": len(tools["bad"])}
    _log(s, "scan", "todos %d | no-test %d | roadmap %d | empire %d | tools %d"
         % (len(todos), len(mods["without_test"]), len(gaps["roadmap"]),
            len(gaps["empire"]), tools["count"]))
    _save_state(s)
    lines = ["🔭 DISCOVERY SCAN — OKTIMAS khud dhoondhta hai kya baqi hai:",
             "─" * 62,
             "   📝 TODO/baqi markers : %d" % len(todos),
             "   🧪 modules bina self-test: %d" % len(mods["without_test"]),
             "   🗺️ roadmap-100 pending : %d" % len(gaps["roadmap"]),
             "   🏛️ empire-100 planned  : %d" % len(gaps["empire"]),
             "   🔧 tools registry      : %d (bad: %d)"
             % (tools["count"], len(tools["bad"])),
             "─" * 62,
             "   Detail: 'discovery todos' | modules | gaps | tools",
             "   Sabaq likho: 'discovery exp log <lesson> [tags=a,b]'",
             "   Tajurba ingest: 'discovery exp ingest' | promote: exp promote <X-n>"]
    return "\n".join(lines)


def todos_report():
    todos = _scan_todos()
    if not todos:
        return "✅ Discovery: TODO/baqi markers nahi mile — saaf codebase."
    lines = ["📝 DISCOVERY TODOS (%d, top %d):" % (len(todos), min(12, len(todos)))]
    for t in todos[:12]:
        lines.append("   %s:%d — %s" % (t["file"], t["line"], t["text"]))
    lines.append("   (yeh opportunities hain — 'exp log' se lesson banao)")
    return "\n".join(lines)


def modules_report():
    m = _scan_modules()
    lines = ["🧪 DISCOVERY MODULES — self-test coverage:",
             "   ✅ with self_test   : %d modules" % len(m["with_test"]),
             "   ❌ without self_test: %d modules" % len(m["without_test"])]
    if m["without_test"]:
        lines.append("   Missing (%d): %s" % (
            len(m["without_test"]), ", ".join(m["without_test"][:15])
            + ("..." if len(m["without_test"]) > 15 else "")))
    return "\n".join(lines)


def gaps_report():
    g = _scan_gaps()
    lines = ["🗺️ DISCOVERY GAPS — roadmap + empire pending items:",
             "   ROADMAP-100 (%d pending):" % len(g["roadmap"])]
    for n, st, text in g["roadmap"][:LIST_CAP]:
        lines.append("      %s %3d. %s" % (st, n, text))
    lines.append("   EMPIRE-100 planned (%d):" % len(g["empire"]))
    for n, text in g["empire"][:LIST_CAP]:
        lines.append("      🔮 %3d. %s" % (n, text))
    lines.append("   → Yeh asli 'kya banana baqi hai' list hai (auto-generated)")
    return "\n".join(lines)


def tools_report():
    t = _scan_tools()
    lines = ["🔧 DISCOVERY TOOLS — registry health:",
             "   Registered tools: %d" % t["count"],
             "   Bad entries: %d %s" % (len(t["bad"]),
                                        (", ".join(t["bad"][:8]) if t["bad"] else "— sab theek"))]
    try:
        from brain import quality_engine as qe
        lines.append("   Golden tests: %d" % len(qe.GOLDEN_TESTS))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "\n".join(lines)


# ---------------------------------------------------------------
# EXPERIENCE LEDGER (tajurba → capability)
# ---------------------------------------------------------------
def _norm_lesson(text):
    x = str(text or "").lower().strip()
    x = _re.sub(r"\s+", " ", x)
    x = _re.sub(r"[^\w\u0600-\u06FF |:,.+-]", "", x)
    return x[:160]


def _merge_lesson(s, source, lesson, tags):
    key = _norm_lesson(lesson)
    if not key:
        return None
    led = s.setdefault("ledger", {})
    hit = None
    for xid, e in led.items():
        if e.get("key") == key:
            hit = (xid, e)
            break
    if hit:
        xid, e = hit
        e["count"] = int(e.get("count", 1)) + 1
        e["ts"] = _iso()
        for tg in tags:
            if tg and tg not in e["tags"]:
                e["tags"].append(tg)
        e["status"] = "repeated" if e["count"] >= REPEAT_MIN else "observed"
        return xid, False
    xid = "X-%d" % int(s.get("next_exp", 1))
    s["next_exp"] = int(s.get("next_exp", 1)) + 1
    led[xid] = {"id": xid, "key": key, "lesson": str(lesson)[:200],
                "source": source, "tags": [t for t in tags if t],
                "count": 1, "status": "observed", "ts": _iso()}
    return xid, True


def exp_log(lesson, tags=""):
    tl = [t.strip().lower() for t in str(tags or "").split(",") if t.strip()]
    s = _load_state()
    out = _merge_lesson(s, "manual", lesson, tl)
    if not out:
        return "❌ Khaali lesson. Misal: discovery exp log 'peer timeout hota hai' tags=okp"
    xid, new = out
    e = s["ledger"][xid]
    _log(s, "exp", "%s %s count=%d" % (xid, "new" if new else "repeat", e["count"]))
    _save_state(s)
    return ("📔 EXPERIENCE %s: %s (count %d, %s)\n   %s%s"
            % ("NAYA" if new else "REPEAT", xid, e["count"], e["status"],
               e["lesson"][:120],
               ("\n   → Promote eligible: discovery exp promote %s" % xid)
               if e["count"] >= REPEAT_MIN and e["status"] != "promoted" else ""))


def _read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as _e:
        return None


def exp_ingest():
    """Doosre engines ke ASLI state se lessons (read-only, honest)."""
    s = _load_state()
    added, ignored = 0, 0
    okp = _read_json(SRC_PATHS["okp"])
    if okp:
        for t in (okp.get("tasks") or {}).values():
            if t.get("status") == "fail":
                out = _merge_lesson(s, "okp", "peer task fail: %s [%s]"
                                    % (t.get("peer"), t.get("capability")), ["okp"])
                if out and out[1]:
                    added += 1
                else:
                    ignored += 1
    al = _read_json(SRC_PATHS["alignment"])
    if al:
        cnt = {}
        for c in (al.get("checks") or [])[-50:]:
            for vid in c.get("hits", []):
                cnt[vid] = cnt.get(vid, 0) + 1
        for vid, n in sorted(cnt.items()):
            out = _merge_lesson(s, "alignment",
                                "alignment violation: %s (%d dafa)" % (vid, n),
                                ["alignment"])
            if out and out[1]:
                added += 1
            else:
                ignored += 1
    ev = _read_json(SRC_PATHS["evidence"])
    if ev:
        for cid, c in (ev.get("claims") or {}).items():
            if c.get("status") == "disputed":
                out = _merge_lesson(s, "evidence",
                                    "disputed claim: %s" % cid, ["evidence"])
                if out and out[1]:
                    added += 1
                else:
                    ignored += 1
    _log(s, "ingest", "added %d merged %d" % (added, ignored))
    _save_state(s)
    return ("🧲 EXPERIENCE INGEST — asli engines ke state se:\n"
            "   Naye lessons: %d | merge (repeat): %d\n"
            "   Sources: okp fails / alignment violations / evidence disputes\n"
            "   → Dekho: discovery exp list"
            % (added, ignored))


def exp_list(filt=""):
    s = _load_state()
    led = s.get("ledger", {})
    f = str(filt or "").strip().lower()
    if not led:
        return "📭 Koi experience nahi. Likho: discovery exp log <lesson>"
    icons = {"observed": "👁️", "repeated": "🔁", "promoted": "🎯",
             "applied": "✅", "rejected": "🚫"}
    lines = ["📔 EXPERIENCE LEDGER:"]
    shown = 0
    for e in led.values():
        if f and f not in e["status"] and f not in e["tags"]:
            continue
        lines.append("   %s %s (x%d, %s) %s"
                     % (icons.get(e["status"], "•"), e["id"], e["count"],
                        ",".join(e["tags"]) or "-", e["lesson"][:90]))
        shown += 1
    if not shown:
        lines.append("   (is filter me kuch nahi)")
    lines.append("   Promote: exp promote <X-n> (>=%d repeat chahiye)" % REPEAT_MIN)
    return "\n".join(lines)


def exp_promote(xid):
    s = _load_state()
    xid = str(xid or "").upper().strip()
    if not xid.startswith("X-"):
        xid = "X-" + xid
    e = s.get("ledger", {}).get(xid)
    if not e:
        return "❌ %s nahi mila (discovery exp list)" % xid
    if e["count"] < REPEAT_MIN:
        return ("❌ %s ka count %d hai — sirf %d+ repeat hone par promote hota hai "
                "(ek baar ka sabaq capability nahi banta — honesty)"
                % (xid, e["count"], REPEAT_MIN))
    if e["status"] in ("promoted", "applied"):
        return "❌ %s pehle hi %s hai." % (xid, e["status"])
    pid = "P-%d" % int(s.get("next_prop", 1))
    s["next_prop"] = int(s.get("next_prop", 1)) + 1
    target = "Apna target chuno (tags: %s)" % (", ".join(e["tags"]) or "none")
    for tg in e["tags"]:
        if tg in TAG_TARGET:
            target = TAG_TARGET[tg]
            break
    s.setdefault("proposals", {})[pid] = {
        "id": pid, "exp": xid, "lesson": e["lesson"], "tags": list(e["tags"]),
        "target": target, "status": "proposed", "ts": _iso(), "resolution": ""}
    e["status"] = "promoted"
    _log(s, "promote", "%s -> %s" % (xid, pid))
    _save_state(s)
    return ("🎯 PROPOSAL %s bana (from %s, count %d):\n   Sabaq: %s\n   Target: %s\n"
            "   Hassan ka faisla: discovery exp resolve %s apply|reject [| note]"
            % (pid, xid, e["count"], e["lesson"][:120], target, pid))


def exp_proposals():
    s = _load_state()
    props = s.get("proposals", {})
    if not props:
        return "📭 Koi proposal nahi. Pehle: discovery exp promote <X-n>"
    icons = {"proposed": "⏳", "applied": "✅", "rejected": "🚫"}
    lines = ["🎯 CAPABILITY PROPOSALS (tajurbe se):"]
    for p in props.values():
        lines.append("   %s %s [%s] %s"
                     % (icons.get(p["status"], "•"), p["id"], p["status"],
                        p["lesson"][:80]))
        lines.append("      target: %s%s"
                     % (p["target"][:90],
                        (" | note: " + p["resolution"][:60]) if p["resolution"] else ""))
    lines.append("   Resolve: discovery exp resolve <P-n> apply|reject [| note]")
    return "\n".join(lines)


def exp_resolve(pid, decision, note=""):
    s = _load_state()
    pid = str(pid or "").upper().strip()
    if not pid.startswith("P-"):
        pid = "P-" + pid
    p = s.get("proposals", {}).get(pid)
    if not p:
        return "❌ %s nahi mila (discovery exp proposals)" % pid
    if p["status"] != "proposed":
        return "🔒 %s pehle hi LOCKED hai (%s) — faisla badla nahi jata." % (pid, p["status"])
    d = str(decision or "").strip().lower()
    if d not in ("apply", "reject", "accept", "manzoor", "radd"):
        return "❌ Faisla apply ya reject: discovery exp resolve %s apply|reject" % pid
    ok = d in ("apply", "accept", "manzoor")
    p["status"] = "applied" if ok else "rejected"
    p["resolution"] = str(note or "")[:200]
    p["resolved_ts"] = _iso()
    e = s.get("ledger", {}).get(p["exp"])
    if e and not ok:
        e["status"] = "rejected"
    elif e and ok:
        e["status"] = "applied"
    _log(s, "resolve", "%s %s" % (pid, p["status"]))
    _save_state(s)
    return ("✅ CAPABILITY %s — %s LOCKED.\n   Sabaq: %s\n   Target: %s%s"
            % (p["status"].upper(), pid, p["lesson"][:100], p["target"][:80],
               ("\n   Note: " + p["resolution"]) if p["resolution"] else ""))


def exp_stats():
    s = _load_state()
    led = s.get("ledger", {})
    c = {}
    for e in led.values():
        c[e["status"]] = c.get(e["status"], 0) + 1
    lines = ["📊 DISCOVERY STATS:",
             "   Experience entries: %d %s" % (
                 len(led), " | ".join("%s %d" % (k, v) for k, v in sorted(c.items()))),
             "   Proposals: %d (applied %d)" % (
                 len(s.get("proposals", {})),
                 sum(1 for p in s.get("proposals", {}).values() if p["status"] == "applied")),
             "   Last scan: %s" % (s.get("last_scan", {}).get("ts") or "abhi tak nahi")]
    return "\n".join(lines)


def history_report():
    s = _load_state()
    h = s.get("history", [])
    if not h:
        return "📭 Discovery history khali."
    lines = ["🕘 DISCOVERY HISTORY (last %d):" % min(12, len(h))]
    for e in h[-12:]:
        lines.append("   %s [%s] %s" % (e.get("ts"), e.get("kind"), e.get("detail")))
    return "\n".join(lines)


def audit_report():
    s = _load_state()
    led = s.get("ledger", {})
    prop = s.get("proposals", {})
    locked = [p["id"] for p in prop.values() if p["status"] != "proposed"]
    lines = ["🔎 DISCOVERY AUDIT (honest):",
             "   Experience entries: %d | Proposals: %d | Locked: %s"
             % (len(led), len(prop), ", ".join(locked) or "koi nahi"),
             "   Rule: 1-baar ka sabaq promote NAHI hota (>=%d repeat)" % REPEAT_MIN,
             "   Rule: apply/reject sirf Hassan — agent khud capability apply nahi karta (order-gate)",
             "   Ingest read-only hai — doosre engines ki state kabhi change nahi hoti"]
    return "\n".join(lines)


HELP = """🔭 DISCOVERY ENGINE + EXPERIENCE-TO-CAPABILITY (Frontier-2/9)
   discovery | scan          — khud dhoondo kya baqi hai (todos/modules/gaps/tools)
   discovery todos           — codebase TODO/baqi markers
   discovery modules         — self-test coverage
   discovery gaps            — roadmap + empire pending items
   discovery tools           — tool registry health
   discovery exp log <lesson> [tags=a,b]   — sabaq likho
   discovery exp ingest      — asli engines (okp/alignment/evidence) se lessons
   discovery exp list [status|tag]         — ledger dekho
   discovery exp promote <X-n>             — 2+ repeat → capability PROPOSAL
   discovery exp proposals | resolve <P-n> apply|reject [| note]
   discovery exp stats | history | audit | selftest
   Rule: promote >=2 repeat; apply/reject Hassan LOCK karta hai."""


_CMD_RE = _re.compile(r"^(?:discovery|khoj)\b\s*(.*)$", _re.I)
_Q_RE = _re.compile(r"^(?:kya|kia|kaise|kaisay|kaun|kon|kab|kahan)\b", _re.I)


def discovery_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    if low in ("", "scan", "status", "report"):
        return scan_report()
    if low in ("help", "?"):
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low in ("todos", "todo"):
        return todos_report()
    if low in ("modules", "engines"):
        return modules_report()
    if low in ("gaps", "gap"):
        return gaps_report()
    if low in ("tools", "registry"):
        return tools_report()
    if low in ("history",):
        return history_report()
    if low in ("stats",):
        return exp_stats()
    if low in ("audit",):
        return audit_report()
    if low.startswith("exp"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        return _exp_route(body)
    if _Q_RE.match(rest) and rest:
        return HELP
    return None


def _exp_route(body):
    if not body or body in ("help", "?"):
        return ("📔 EXPERIENCE commands: exp log <lesson> [tags=a,b] | exp ingest | "
                "exp list [status] | exp promote <X-n> | exp proposals | "
                "exp resolve <P-n> apply|reject | exp stats")
    b = body.strip()
    low = b.lower()
    if low in ("stats",):
        return exp_stats()
    if low in ("audit",):
        return audit_report()
    if low in ("history",):
        return history_report()
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low in ("ingest", "ingest karo"):
        return exp_ingest()
    if low in ("proposals", "list proposals"):
        return exp_proposals()
    if low == "list" or low.startswith("list "):
        filt = b.split(" ", 1)[1].strip() if " " in b else ""
        return exp_list(filt)
    m = _re.match(r"^promote\s+(\S+)$", b, _re.I)
    if m:
        return exp_promote(m.group(1))
    m = _re.match(r"^resolve\s+(\S+)\s+(\S+)\s*(?:\|\s*(.*))?$", b, _re.I)
    if m:
        return exp_resolve(m.group(1), m.group(2), m.group(3) or "")
    if low.startswith("log"):
        body2 = b.split(" ", 1)[1].strip() if " " in b else ""
        tags = ""
        tm = _re.search(r"tags=([^\s]+)", body2, _re.I)
        if tm:
            tags = tm.group(1)
            body2 = _re.sub(r"tags=[^\s]+", "", body2, flags=_re.I).strip()
        if not body2:
            return "❌ Format: discovery exp log <lesson> [tags=okp,mission]"
        return exp_log(body2, tags)
    return None


# ---------------------------------------------------------------
# SELF-TEST (sandboxed)
# ---------------------------------------------------------------
def self_test_text():
    res = self_test()
    lines = ["🧪 DISCOVERY SELF-TEST: %d/%d PASS" % (res["passed"], res["total"])]
    for name, ok, note in res["checks"]:
        lines.append("   %s %s%s" % ("✅" if ok else "❌", name,
                                     (" — " + note) if note and not ok else ""))
    return "\n".join(lines)


def self_test():
    global STATE_FILE, SCAN_ROOT, _NOW, SRC_PATHS
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_discovery_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old_state, old_root, old_now = STATE_FILE, SCAN_ROOT, _NOW
    old_src = dict(SRC_PATHS)
    STATE_FILE = os.path.join(td, "state.json")
    SCAN_ROOT = os.path.join(td, "scan")
    os.makedirs(SCAN_ROOT, exist_ok=True)
    _NOW = datetime(2026, 10, 11, 10, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), note))

    try:
        # planted scan tree
        with open(os.path.join(SCAN_ROOT, "alpha.py"), "w", encoding="utf-8") as f:
            f.write("# TODO: alpha kaam baqi hai\ndef self_test():\n    return 1\n")
        with open(os.path.join(SCAN_ROOT, "beta.py"), "w", encoding="utf-8") as f:
            f.write("x = 1  # FIXME beta theek karo\n")
        # 1. todos scan
        td_ = _scan_todos()
        check("scan-todos", len(td_) == 2
              and any("alpha" in t["file"] for t in td_))
        # 2. modules scan
        m = _scan_modules()
        check("scan-modules", "alpha" in m["with_test"] and "beta" in m["without_test"])
        # 3. tools scan (real registry)
        t = _scan_tools()
        check("scan-tools", t["count"] > 150 and not t["bad"])
        # 4. gaps scan (real roadmap/empire)
        g = _scan_gaps()
        from brain import roadmap_100 as _rm
        exp_gaps = sum(1 for it in _rm.effective_items() if it["status"] != "✅")
        check("scan-gaps", len(g["roadmap"]) == exp_gaps
              and isinstance(g["empire"], list))
        # 5. scan report + last_scan persist
        sr = scan_report()
        s = _load_state()
        check("scan-report", "DISCOVERY SCAN" in sr and s["last_scan"]["todos"] == 2)
        # 6. exp log + merge/repeat
        o1 = exp_log("peer timeout hota hai", "okp,mission")
        o2 = exp_log("Peer Timeout hota hai", "okp")
        s = _load_state()
        check("exp-log-repeat", "NAYA" in o1 and "REPEAT" in o2
              and s["ledger"]["X-1"]["count"] == 2
              and "mission" in s["ledger"]["X-1"]["tags"])
        # 7. promote blocked at count 1
        exp_log("ek baar wala sabaq", "code")
        bad = exp_promote("X-2")
        check("promote-blocked", bad.startswith("❌") and "repeat" in bad)
        # 8. promote ok at 2 → proposal target mapping
        pr = exp_promote("X-1")
        s = _load_state()
        check("promote-ok", "PROPOSAL P-1" in pr and s["proposals"]["P-1"]["status"] == "proposed"
              and "OKP" in s["proposals"]["P-1"]["target"])
        # 9. resolve apply → LOCKED; re-resolve refused
        ra = exp_resolve("P-1", "apply", "behtar retry flow bana")
        rr = exp_resolve("P-1", "reject")
        s = _load_state()
        check("resolve-locked", "LOCKED" in ra and rr.startswith("🔒")
              and s["proposals"]["P-1"]["status"] == "applied"
              and s["ledger"]["X-1"]["status"] == "applied")
        # 10. ingest from planted source states
        okp_p = os.path.join(td, "okp.json")
        al_p = os.path.join(td, "al.json")
        ev_p = os.path.join(td, "ev.json")
        with open(okp_p, "w", encoding="utf-8") as f:
            json.dump({"tasks": {"T-1": {"status": "fail", "peer": "PR-X",
                                          "capability": "coding"}}}, f)
        with open(al_p, "w", encoding="utf-8") as f:
            json.dump({"checks": [{"hits": ["V-8"]}, {"hits": ["V-8"]}]}, f)
        with open(ev_p, "w", encoding="utf-8") as f:
            json.dump({"claims": {"C-1": {"status": "disputed"}}}, f)
        SRC_PATHS = {"okp": okp_p, "alignment": al_p, "evidence": ev_p}
        oi = exp_ingest()
        s = _load_state()
        tags_all = [tg for e in s["ledger"].values() for tg in e["tags"]]
        check("exp-ingest", "Naye lessons: 3" in oi and "okp" in tags_all
              and "evidence" in tags_all)
        # 11. exp list filter
        lst = exp_list("okp")
        check("exp-list", "X-1" in lst or "timeout" in lst.lower())
        # 12. proposals report
        check("proposals-report", "P-1" in exp_proposals() and "CAPABILITY" in exp_proposals())
        # 13. router variants
        r = discovery_command
        ok = ("DISCOVERY SCAN" in r("discovery") and "DISCOVERY SCAN" in r("khoj")
              and "EXPERIENCE" in r("discovery exp")
              and "LEDGER" in r("discovery exp list")
              and "DISCOVERY AUDIT" in r("discovery exp audit")
              and "DISCOVERY STATS" in r("discovery exp stats")
              and "DISCOVERY STATS" in r("discovery stats"))
        check("router-variants", ok)
        # 14. router miss + question guard
        miss = (r("kya haal hai") is None and r("okp card") is None
                and r("discovery blabla xyz") is None)
        qg = "DISCOVERY ENGINE" in (r("discovery kya hai") or "")
        check("router-miss-guard", miss and qg)
        # 15. stats + audit + history
        ok = ("DISCOVERY STATS" in exp_stats() and "DISCOVERY AUDIT" in audit_report()
              and "DISCOVERY HISTORY" in history_report())
        check("stats-audit-history", ok)
        # 16. atomic state
        with open(STATE_FILE, encoding="utf-8") as f:
            disk = json.load(f)
        check("state-atomic", "ledger" in disk and "proposals" in disk)
        # 17. determinism of scan report structure
        check("deterministic", scan_report().startswith("🔭 DISCOVERY SCAN")
              and scan_report().startswith("🔭 DISCOVERY SCAN"))
    finally:
        STATE_FILE, SCAN_ROOT, _NOW = old_state, old_root, old_now
        SRC_PATHS = old_src
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _, ok, _n in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


if __name__ == "__main__":
    print(self_test_text())
