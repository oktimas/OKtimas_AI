"""
WAVE-16 — POWER PACK: cheezein jo duniya ke agents mein rarely — sab ek jagah.
(1) SUCCESS TRACKER — har kaam ka result log + success-rate report
(2) RESEARCH AGENT — deep research (LLM sirf Hassan ke hukam par — credits)
(3) WRITER AGENT — professional long-form content (LLM hukam par)
(4) GIT OPS — code versioning/push (hukam par hi)
(5) PLUGIN HUB — local plugin enable/disable
"""
import json
import os
import subprocess
import time

_BRAIN = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_BRAIN)
_LOG = os.path.join(_BRAIN, "success_log.jsonl")
_PLUGINS_JSON = os.path.join(_BRAIN, "plugins.json")
_PLUGINS_DIR = os.path.join(_BRAIN, "plugins")


# ============ (1) SUCCESS TRACKER ============
def track(name, ok, detail=""):
    try:
        rec = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"),
               "name": str(name)[:60], "ok": bool(ok),
               "detail": str(detail)[:160]}
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass


def success_report():
    if not os.path.exists(_LOG):
        return "📊 SUCCESS TRACKER\nAbhi koi record nahi — kaam hote hi rates yahan aayenge."
    counts = {}
    total = ok = 0
    recent = []
    try:
        with open(_LOG, encoding="utf-8", errors="replace") as f:
            for ln in f:
                ln = ln.strip()
                if not ln:
                    continue
                try:
                    r = json.loads(ln)
                except ValueError:
                    continue
                total += 1
                good = bool(r.get("ok"))
                ok += 1 if good else 0
                n = r.get("name", "?")
                c = counts.setdefault(n, [0, 0])
                c[0] += 1
                c[1] += 1 if good else 0
                recent.append(r)
    except OSError:
        return "⚠️ success log parh nahi saka"
    lines = ["📊 SUCCESS TRACKER", "─" * 40,
             "Overall: %d/%d (%.0f%%)" % (ok, total, 100.0 * ok / total if total else 0)]
    ranked = sorted(counts.items(), key=lambda kv: -kv[1][0])[:10]
    for n, (t, g) in ranked:
        lines.append("  %-22s %d/%d (%.0f%%)" % (n, g, t, 100.0 * g / t if t else 0))
    if recent:
        lines.append("")
        lines.append("RECENT:")
        for r in recent[-5:][::-1]:
            lines.append("  %s %s %s — %s" % (r.get("ts", "")[5:16],
                           "✅" if r.get("ok") else "❌",
                           r.get("name", "?"), r.get("detail", "")[:60]))
    return "\n".join(lines)


# ============ (2)+(3) RESEARCH / WRITER (LLM hukam par) ============
def _llm(prompt):
    from brain.universal_llm import universal_llm
    for meth in ("chat", "generate", "complete", "ask"):
        fn = getattr(universal_llm, meth, None)
        if callable(fn):
            return str(fn(prompt))
    raise RuntimeError("universal_llm interface nahi mila")


def research_agent(topic):
    topic = (topic or "").strip()
    if not topic:
        return ("🔬 RESEARCH AGENT\n"
                "research <topic> — deep research (LLM credits lagenge)\n"
                "Example: research Pakistan mein AI startups ka market 2026")
    out = _llm(
        "You are OKTIMAS Deep Research Agent. Topic: %s\n"
        "Structure: (1) EXECUTIVE SUMMARY (2) KEY FINDINGS — 8-12 specific "
        "bullets (3) RISKS/UNKNOWNS (4) ACTION PLAN for Hassan.\n"
        "No fluff. Roman Urdu/English mix." % topic)
    track("research", True, topic[:80])
    return "🔬 RESEARCH: %s\n\n%s" % (topic, out)


def writer_agent(order):
    order = (order or "").strip()
    if not order:
        return ("✍️ WRITER AGENT\n"
                "writer <kya likhna hai> | <style optional>\n"
                "Example: writer email to client about delayed delivery | polite-firm")
    if "|" in order:
        topic, style = [x.strip() for x in order.split("|", 1)]
    else:
        topic, style = order, "professional"
    out = _llm(
        "You are OKTIMAS Writer Agent. Write in style '%s':\n%s\n\n"
        "Direct output only — no meta commentary." % (style, topic))
    track("writer", True, topic[:80])
    return "✍️ WRITER (%s):\n\n%s" % (style, out)


# ============ (4) GIT OPS ============
def _git(args):
    try:
        p = subprocess.run(["git"] + args, cwd=_ROOT, capture_output=True,
                           text=True, timeout=30, encoding="utf-8",
                           errors="replace")
        out = ((p.stdout or "") + (p.stderr or "")).strip()
        return out[:1500] if out else "(koi output nahi)"
    except Exception as e:
        return "⚠️ git error: %s" % e


def git_ops(text):
    t = (text or "").strip()
    rest = t[4:].strip() if t.lower().startswith("git") else t
    rl = rest.lower()
    if rl.startswith("push"):
        return "🚀 GIT PUSH\n" + _git(["push"])
    if rl.startswith("commit"):
        msg = rest[7:].strip()
        if not msg:
            return "⚠️ Commit message do: git commit <message>"
        s = _git(["add", "-A"])
        c = _git(["commit", "-m", msg])
        track("git-commit", "nothing to commit" not in c.lower(), msg[:60])
        return "💾 GIT COMMIT\n" + c
    if rl.startswith("log"):
        return "📜 GIT LOG\n" + _git(["log", "--oneline", "-10"])
    if rl.startswith("diff"):
        return "🔍 GIT DIFF\n" + _git(["diff", "--stat"])
    out = _git(["status", "--short", "--branch"])
    track("git-status", True)
    return "📂 GIT STATUS\n" + out


# ============ (5) PLUGIN HUB ============
def _load_plugins():
    try:
        with open(_PLUGINS_JSON, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"enabled": {}}


def _save_plugins(reg):
    try:
        tmp = _PLUGINS_JSON + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(reg, f, ensure_ascii=False, indent=1)
        os.replace(tmp, _PLUGINS_JSON)
    except OSError:
        pass


def plugin_command(text):
    t = (text or "").lower().strip()
    reg = _load_plugins()
    parts = t.split()
    if len(parts) >= 2 and parts[1] in ("enable", "on"):
        name = parts[2] if len(parts) > 2 else ""
        if not name:
            return "⚠️ Plugin naam do: plugin enable <naam>"
        reg["enabled"][name] = True
        _save_plugins(reg)
        track("plugin", True, "enable " + name)
        return "✅ Plugin enabled: %s (restart ke baad load hoga)" % name
    if len(parts) >= 2 and parts[1] in ("disable", "off"):
        name = parts[2] if len(parts) > 2 else ""
        reg["enabled"][name] = False
        _save_plugins(reg)
        track("plugin", True, "disable " + name)
        return "⛔ Plugin disabled: %s" % name
    found = []
    try:
        os.makedirs(_PLUGINS_DIR, exist_ok=True)
        for fn in sorted(os.listdir(_PLUGINS_DIR)):
            if fn.endswith(".py"):
                found.append(fn[:-3])
    except OSError:
        pass
    lines = ["🔌 PLUGIN HUB", "─" * 40,
             "Dir: brain/plugins/ (abhi %d plugin%s)" % (len(found), "" if len(found) == 1 else "s")]
    for n in found:
        on = reg["enabled"].get(n, False)
        lines.append("  %s %s — %s" % ("🟢" if on else "⚪", n,
                                       "ON" if on else "off"))
    if not found:
        lines.append("  (khaali — apni .py plugins yahan daalo)")
    lines.append("")
    lines.append("Commands: plugin enable <naam> | plugin disable <naam>")
    return "\n".join(lines)


# ============ ROUTER ============
def power_command(text):
    t = (text or "").strip()
    tl = t.lower()
    if tl.startswith("presence"):
        from brain.live_presence import presence_command
        return presence_command(t)
    if tl.startswith("research"):
        return research_agent(t[8:].strip())
    if tl.startswith("writer") or tl.startswith("write "):
        return writer_agent(t.split(None, 1)[1].strip()
                            if len(t.split(None, 1)) > 1 else "")
    if tl.startswith("git"):
        return git_ops(t)
    if tl.startswith("plugin"):
        return plugin_command(t)
    if tl.startswith("success"):
        return success_report()
    return ("⚡ POWER PACK commands:\n"
            "  presence on|off|status|events — live screen presence\n"
            "  research <topic> — deep research (LLM credits)\n"
            "  writer <order> | <style> — long-form content (LLM credits)\n"
            "  git status|commit <msg>|push|log — code versioning\n"
            "  plugin list|enable <n>|disable <n> — plugin hub\n"
            "  success report — kaam ki success-rate")
