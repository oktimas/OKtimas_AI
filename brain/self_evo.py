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
OKTIMAS SAFE SELF-EVOLUTION ENGINE v1.0 — Frontier bet #2.
"agent khud behtar ho, magar provably safe tareeqe se."

Loop: OBSERVE -> HYPOTHESIZE -> SANDBOX -> VERIFY -> APPROVE (ORDER-GATE)
      -> RELEASE -> MONITOR -> ROLLBACK

Safety invariants (code-enforced):
- CORE_PROTECTED files kabhi target nahi ho sakte: safety core, keys,
  evaluator (judge apne replacement ko grade nahi karta), qanoon, routing,
  aur ye engine khud.
- Kuch bhi auto-apply NAHI hota: sirf Hassan ka explicit 'evolve apply <id>'.
- Sandbox live file ko haath nahi lagata (temp par compile gate).
- Verify in-place chalta hai MAGAR try/finally me HAR haal me restore hota hai
  (dry-run) — full golden suite fresh subprocess me naye code par chalti hai.
- Release par dobara golden + auto-rollback agar regression.
- Har release ki provenance: backup path + md5 hashes + golden score + ts.

Zero-LLM core: propose me content direct do -> poora lifecycle LLM ke bina.
LLM modes: 'evolve hypothesize <file>' (proposals) + instruction wale
proposals ka rewrite sandbox phase me hota hai (coding_agent._ask).
"""

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime

BRAIN = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(BRAIN)
BACKUP_DIR = os.path.join(BRAIN, "backups", "self_evo")
STATE_FILE = os.path.join(BRAIN, "self_evo_state.json")

# Ye files evolution ke liye IMMUTABLE hain (Hassan ke hukam se bhi nahi)
CORE_PROTECTED = {
    "self_evo.py": "evolution engine khud",
    "guardrails.py": "defense — attacker ki pehli nishani",
    "tool_certificates.py": "permissions — khud ko permission nahi de sakta",
    "action_safety.py": "approval gates",
    "approval_system.py": "approval queue",
    "key_manager.py": "API keys",
    "quality_engine.py": "judge — evaluator apne replacement ko grade nahi karta",
    "oktimas_constitution.py": "qanoon",
    "master_brain.py": "routing core",
}

MIN_CONTENT = 40          # itna chhota code evolve ke liye nahi
MAX_FILE = 120_000        # target file cap
MAX_CONTENT = 400_000     # naya content cap

_GOLDEN_RUNNER = None     # test injection; None = real subprocess


# ---------------------------------------------------------------
# STATE
# ---------------------------------------------------------------
def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if isinstance(s, dict) and "proposals" in s:
            return s
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"proposals": {}, "releases": [], "history": [], "next_id": 1}


def _save_state(s):
    d = os.path.dirname(STATE_FILE)
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    try:
        with open(fd, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
        os.replace(tmp, STATE_FILE)
    except Exception as _e:
        try:
            os.unlink(tmp)
        except Exception as _e:
            _sf_log(__file__, 0, _e)


def _now():
    return datetime.now().isoformat(timespec="seconds")


def _norm_pid(x):
    x = str(x).strip().upper()
    if x.startswith("SE-"):
        x = x[3:]
    try:
        return f"SE-{int(x):03d}"
    except ValueError:
        return x


def _safe_target(rel):
    """(path, None) ya (None, error). Guards: sirf brain/*.py, exists,
    <120KB, no traversal/subfolder, NOT core-protected."""
    rel = (rel or "").replace("\\", "/").strip()
    if rel.startswith("brain/"):
        rel = rel[6:]
    if not rel or not rel.endswith(".py"):
        return None, "sirf brain/*.py files"
    if "/" in rel or ".." in rel:
        return None, "traversal/subfolder allowed nahi"
    if rel in CORE_PROTECTED:
        return None, f"CORE-PROTECTED ({CORE_PROTECTED[rel]}) — ye file kabhi evolve nahi hoti"
    p = os.path.join(BRAIN, rel)
    if os.path.dirname(os.path.abspath(p)) != BRAIN:
        return None, "brain ke bahar"
    if not os.path.exists(p):
        return None, "file mojood nahi"
    if os.path.getsize(p) > MAX_FILE:
        return None, "file 120KB se bari"
    return p, None


# ---------------------------------------------------------------
# GOLDEN RUNNER (fresh subprocess — naya code import hota hai)
# ---------------------------------------------------------------
def _run_golden():
    """Return {passed,total} ya None (crash/timeout)."""
    if _GOLDEN_RUNNER is not None:
        try:
            r = _GOLDEN_RUNNER()
            return r if isinstance(r, dict) else None
        except Exception as _e:
            return None
    code = ("import json;from brain import quality_engine as qe;"
            "r=qe.run_golden();"
            "print('OKT_EVO_RES'+json.dumps({'passed':r['passed'],'total':r['total']}))")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        p = subprocess.run([sys.executable, "-X", "utf8", "-c", code],
                           cwd=BASE, capture_output=True, text=True,
                           timeout=240, env=env)
        for line in (p.stdout or "").splitlines():
            if line.startswith("OKT_EVO_RES"):
                return json.loads(line[len("OKT_EVO_RES"):])
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return None


# ---------------------------------------------------------------
# OBSERVE — failure signals digest (zero-LLM)
# ---------------------------------------------------------------
def observe():
    lines = ["👁️ EVOLVE OBSERVE — failure signals (zero-LLM digest):"]
    try:
        with open(os.path.join(BRAIN, "self_heal_log.json"), encoding="utf-8") as f:
            heals = json.load(f)
        if isinstance(heals, list) and heals:
            for h in heals[-3:]:
                lines.append(f"   🩹 heal [{str(h.get('severity', '?'))[:6]}] "
                             f"{str(h.get('kind', '?'))[:24]} — {str(h.get('detail', ''))[:56]}")
        else:
            lines.append("   🩹 self-heal: koi incident nahi")
    except Exception as _e:
        lines.append("   🩹 self-heal log: khaali")
    try:
        from brain import quality_engine as qe
        hist = [r for r in qe._load_history() if not r.get("probe")]
        if hist:
            last = hist[-1]
            fails = [r["name"] for r in last.get("results", []) if not r.get("ok")]
            tail = f"FAIL: {', '.join(fails[:4])}" if fails else "sab pass ✅"
            lines.append(f"   🧪 golden: {last.get('passed')}/{last.get('total')} — {tail}")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        from brain.quality_engine import llm_metrics
        for prov, m in list(llm_metrics(max_rows=500).items())[:4]:
            if m.get("calls_fail", 0) > m.get("calls_ok", 0):
                lines.append(f"   🔌 llm {prov}: fail {m['calls_fail']} > ok {m['calls_ok']}")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        from brain.roadmap_100 import effective_items
        gaps = [it["n"] for it in effective_items() if it["status"] != "✅"]
        lines.append(f"   🗺️ roadmap gaps: {len(gaps)} items baqi")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    lines.append("   💡 Agla: 'evolve hypothesize <file>' (LLM) ya "
                 "'evolve propose <file> | <title> | <why>' (manual)")
    return "\n".join(lines)


# ---------------------------------------------------------------
# HYPOTHESIZE
# ---------------------------------------------------------------
def propose(file, title="", why="", risk="medium", instruction="", content=""):
    p, err = _safe_target(file)
    if not p:
        return f"❌ Proposal reject — {err}"
    s = _load_state()
    pid = f"SE-{s.get('next_id', 1):03d}"
    s["next_id"] = s.get("next_id", 1) + 1
    s["proposals"][pid] = {
        "id": pid, "file": os.path.basename(p),
        "title": (title or "").strip() or "untitled",
        "why": (why or "").strip(), "risk": risk or "medium",
        "instruction": (instruction or "").strip(),
        "content": content or "", "status": "pending", "created": _now(),
    }
    _save_state(s)
    kind = ("content ready ✅" if content else
            ("LLM rewrite at sandbox" if instruction else
             "instruction khaali — sandbox par title/why se LLM rewrite hoga"))
    return (f"📝 Proposal {pid} bana — {os.path.basename(p)}\n"
            f"   {s['proposals'][pid]['title']} | risk: {s['proposals'][pid]['risk']}\n"
            f"   {kind}\n"
            f"   🚦 ORDER-GATE: kuch apply nahi hoga jab tak aap 'evolve apply {pid}' na bolo.\n"
            f"   Agla: evolve sandbox {pid}")


def _llm_rewrite(target, prop):
    try:
        from brain import coding_agent as ca
        with open(target, encoding="utf-8", errors="replace") as f:
            old = f.read()
        task = prop.get("instruction") or prop.get("title") or prop.get("why")
        prompt = (
            "You are a senior Python engineer. Upgrade this file for OKTIMAS AI agent.\n"
            f"FILE: brain\\{prop['file']}\nTASK: {task}\n"
            f"CONTEXT (why): {prop.get('why', '')}\n\n"
            "CURRENT FULL FILE:\n```python\n" + old + "\n```\n\n"
            "Write the COMPLETE new file code (nothing skipped, no '...' placeholders). "
            "Syntax must be 100% valid Python. "
            'Return ONLY JSON: {"code": "<complete new file>"}'
        )
        r = ca._ask(prompt)
        if isinstance(r, dict) and not r.get("error"):
            code = r.get("code") or r.get("content")
            if isinstance(code, str) and len(code.strip()) >= MIN_CONTENT:
                return code
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return None


def hypothesize(file):
    """LLM se 2-4 upgrade proposals — ORDER-GATE, kuch apply nahi hota."""
    p, err = _safe_target(file)
    if not p:
        return f"❌ Hypothesize reject — {err}"
    try:
        from brain import coding_agent as ca
        with open(p, encoding="utf-8", errors="replace") as f:
            old = f.read()
        prompt = (
            "You are a senior AI-systems engineer reviewing ONE file of OKTIMAS "
            "(Hassan ka autonomous AI agent, Python). Analyze it and propose 2-4 "
            "concrete upgrades (robustness, features, performance, safety) that "
            "make it MORE powerful without breaking its current interfaces.\n\n"
            f"FILE: brain\\{os.path.basename(p)}\n"
            "CURRENT CODE:\n```python\n" + old[:6000] + "\n```\n\n"
            "Return ONLY JSON: {\"proposals\": [{\"title\": \"...\", \"why\": \"...\", "
            "\"risk\": \"low|medium|high\", \"instruction\": \"precise change spec\"}]}"
        )
        r = ca._ask(prompt)
        if not isinstance(r, dict) or r.get("error"):
            return "❌ LLM ne proposals nahi diye (provider masla) — dobara try karo."
        props = r.get("proposals") or []
        if not isinstance(props, list) or not props:
            return "❌ LLM se valid proposals nahi aaye — dobara try karo."
        out = [f"🧠 HYPOTHESIZE — {os.path.basename(p)} ke liye {len(props)} proposals:"]
        for pr in props[:4]:
            if not isinstance(pr, dict):
                continue
            msg = propose(os.path.basename(p), str(pr.get("title", "?")),
                          str(pr.get("why", "")),
                          str(pr.get("risk", "medium")),
                          str(pr.get("instruction", "")))
            first = msg.splitlines()[0]
            out.append(f"   {first}")
            out.append(f"      why: {str(pr.get('why', ''))[:100]}")
        out.append("   🚦 ORDER-GATE: kuch apply nahi hua. Har proposal: "
                   "sandbox → verify → phir 'evolve apply <id>'")
        return "\n".join(out)
    except Exception as e:
        return f"❌ Hypothesize error: {e}"


# ---------------------------------------------------------------
# SANDBOX — fast gates on TEMP copy (live file untouched)
# ---------------------------------------------------------------
def sandbox(pid):
    s = _load_state()
    prop = s["proposals"].get(_norm_pid(pid))
    if not prop:
        return f"❌ Proposal {pid} nahi mila"
    if prop["status"] not in ("pending", "sandbox_failed", "verify_failed"):
        return f"❌ {prop['id']} status '{prop['status']}' — sandbox is phase me nahi"
    target, err = _safe_target(prop["file"])
    if not target:
        return f"❌ Sandbox block — {err}"
    content = prop.get("content") or ""
    if not content:
        rewrite = _llm_rewrite(target, prop)
        if not rewrite:
            return (f"❌ Sandbox: LLM rewrite fail ({prop['id']}) — provider masla. "
                    f"Dobara: evolve sandbox {prop['id']}")
        content = rewrite
    if len(content.strip()) < MIN_CONTENT:
        return f"❌ Sandbox: content bohat chhota (<{MIN_CONTENT} chars) — reject"
    if len(content) > MAX_CONTENT:
        return f"❌ Sandbox: content bohat bara (>{MAX_CONTENT} chars) — reject"
    td = tempfile.mkdtemp(prefix="okt_evo_sbx_")
    try:
        tmp = os.path.join(td, prop["file"])
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(content)
        try:
            import py_compile
            py_compile.compile(tmp, doraise=True)
        except Exception as e:
            prop["status"] = "sandbox_failed"
            prop["content"] = content
            prop["sandbox_err"] = str(e)[:200]
            _save_state(s)
            return (f"❌ SANDBOX FAIL — syntax error. Live file ko kuch nahi hua ✅\n"
                    f"   {str(e)[:200]}")
        try:
            ast.parse(content)
        except Exception as e:
            prop["status"] = "sandbox_failed"
            prop["sandbox_err"] = str(e)[:200]
            _save_state(s)
            return f"❌ SANDBOX FAIL — AST parse error: {str(e)[:160]}"
        prop["content"] = content
        prop["status"] = "sandboxed"
        prop["sandbox_ts"] = _now()
        prop["sandbox_stats"] = {"lines": content.count("\n") + 1,
                                 "bytes": len(content.encode("utf-8"))}
        _save_state(s)
        return (f"✅ SANDBOX PASS — {prop['id']} ready for verify\n"
                f"   {prop['file']}: {prop['sandbox_stats']['lines']} lines, compile clean\n"
                f"   Live file abhi bhi purana hai (sandbox temp par chala).\n"
                f"   Agla: evolve verify {prop['id']} (full golden suite — ~1 min)")
    finally:
        shutil.rmtree(td, ignore_errors=True)


# ---------------------------------------------------------------
# VERIFY — full golden on the NEW code (fresh subprocess), dry-run restore
# ---------------------------------------------------------------
def verify(pid):
    s = _load_state()
    prop = s["proposals"].get(_norm_pid(pid))
    if not prop:
        return f"❌ Proposal {pid} nahi mila"
    if prop["status"] != "sandboxed":
        return f"❌ {prop['id']} status '{prop['status']}' — pehle sandbox pass karwao"
    target, err = _safe_target(prop["file"])
    if not target:
        return f"❌ Verify block — {err}"
    with open(target, encoding="utf-8", errors="replace") as f:
        old = f.read()
    bk = os.path.join(tempfile.gettempdir(), f"okt_evo_verify_{prop['id']}.bak")
    shutil.copy2(target, bk)
    try:
        with open(target, "w", encoding="utf-8") as f:
            f.write(prop["content"])
        res = _run_golden()
    finally:
        shutil.copy2(bk, target)   # dry-run: HAR HAAL me restore
        try:
            os.unlink(bk)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    prop["verify_ts"] = _now()
    if not res:
        prop["status"] = "verify_failed"
        prop["verify_err"] = "golden runner crash/timeout"
        _save_state(s)
        return f"❌ VERIFY FAIL — golden runner crash/timeout ({prop['id']}). File safe ✅"
    prop["verify_result"] = f"{res.get('passed')}/{res.get('total')}"
    if res.get("passed") == res.get("total"):
        prop["status"] = "verified"
        _save_state(s)
        return (f"✅ VERIFIED — {prop['id']}: golden {prop['verify_result']} "
                f"naye code par bhi FULL PASS\n"
                f"   File abhi bhi PURANA hai (verify dry-run). Ab aapka hukam chahiye:\n"
                f"   👉 evolve apply {prop['id']}")
    prop["status"] = "verify_failed"
    _save_state(s)
    return (f"❌ VERIFY FAIL — golden {prop['verify_result']} — naya code regression "
            f"laata. File restored ✅, proposal reject.\n"
            f"   Tip: instruction behtar karke naya proposal banao.")


# ---------------------------------------------------------------
# APPROVE + RELEASE — ORDER-GATE: sirf Hassan ka hukam
# ---------------------------------------------------------------
def apply_proposal(pid):
    s = _load_state()
    prop = s["proposals"].get(_norm_pid(pid))
    if not prop:
        return f"❌ Proposal {pid} nahi mila"
    if prop["status"] != "verified":
        return (f"❌ ORDER-GATE: {prop['id']} status '{prop['status']}' hai — sirf VERIFIED "
                f"proposal apply hota hai.\n   Sequence: sandbox → verify → phir apply")
    target, err = _safe_target(prop["file"])
    if not target:
        return f"❌ Apply block — {err}"
    with open(target, encoding="utf-8", errors="replace") as f:
        old = f.read()
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    bk = os.path.join(BACKUP_DIR, f"{prop['file']}.{ts}.bak")
    shutil.copy2(target, bk)
    h_before = hashlib.md5(old.encode("utf-8")).hexdigest()[:10]
    h_after = hashlib.md5(prop["content"].encode("utf-8")).hexdigest()[:10]
    try:
        with open(target, "w", encoding="utf-8") as f:
            f.write(prop["content"])
        import py_compile
        py_compile.compile(target, doraise=True)
    except Exception as e:
        shutil.copy2(bk, target)
        prop["status"] = "apply_failed"
        prop["apply_err"] = str(e)[:200]
        _save_state(s)
        return f"❌ APPLY FAIL — compile error, AUTO-ROLLBACK ✅ File safe.\n   {str(e)[:200]}"
    res = _run_golden()
    got = f"{res.get('passed')}/{res.get('total')}" if res else "crash"
    if res and res.get("passed") == res.get("total"):
        prop["status"] = "released"
        prop["released_ts"] = ts
        prop["backup"] = os.path.relpath(bk, BASE)
        s["releases"].append({
            "id": prop["id"], "file": prop["file"], "ts": ts,
            "backup": prop["backup"], "hash_before": h_before,
            "hash_after": h_after, "golden": got,
            "released_by": "hassan (order-gate)",
        })
        s["releases"] = s["releases"][-50:]
        _save_state(s)
        return (f"✅ RELEASED — {prop['id']} live ho gaya (aapke hukam se)\n"
                f"   {prop['file']}: {h_before}→{h_after}\n"
                f"   Golden: {got} FULL PASS (fresh process)\n"
                f"   Backup: {prop['backup']}\n"
                f"   ⚠️ OKTIMAS restart karne par asar hoga. Masla: evolve rollback {prop['id']}")
    shutil.copy2(bk, target)   # regression -> AUTO-ROLLBACK
    prop["status"] = "auto_rolled_back"
    prop["verify_err"] = f"post-apply golden {got}"
    s["history"].append({"ts": ts, "id": prop["id"], "file": prop["file"],
                         "result": "AUTO_ROLLBACK", "golden": got})
    _save_state(s)
    return (f"🛑 POST-APPLY REGRESSION — golden {got}. AUTO-ROLLBACK kar diya ✅ "
            f"File purane par safe.\n   Proposal reject. (Verify ke baad environment badla shayad.)")


# ---------------------------------------------------------------
# MONITOR + ROLLBACK
# ---------------------------------------------------------------
def monitor():
    s = _load_state()
    if not s["releases"]:
        return "👀 MONITOR — abhi koi release nahi. Pehle lifecycle chalao (propose→sandbox→verify→apply)."
    last = s["releases"][-1]
    res = _run_golden()
    if not res:
        return "❌ MONITOR — golden runner crash. Manual check karo: quality test"
    now = f"{res.get('passed')}/{res.get('total')}"
    if res.get("passed") == res.get("total") and now == last.get("golden"):
        return (f"👀 MONITOR — {last['id']} ({last['file']}) healthy ✅ golden {now} "
                f"(release ke waqt bhi {last['golden']})")
    if res.get("passed") != res.get("total"):
        return (f"⚠️ MONITOR — REGRESSION DETECTED: golden ab {now} "
                f"(release ke waqt {last['golden']})\n   👉 evolve rollback {last['id']}")
    return f"👀 MONITOR — golden ab {now} (release: {last['golden']})"


def rollback(pid):
    s = _load_state()
    prop = s["proposals"].get(_norm_pid(pid))
    if not prop:
        return f"❌ Proposal {pid} nahi mila"
    if prop["status"] != "released" or not prop.get("backup"):
        return f"❌ {prop['id']} released nahi (status: {prop['status']}) — rollback ki zaroorat nahi"
    bk = os.path.join(BASE, prop["backup"])
    target, err = _safe_target(prop["file"])
    if not (os.path.exists(bk) and target):
        return f"❌ Backup/file nahi mila ({prop['file']})"
    shutil.copy2(bk, target)
    prop["status"] = "rolled_back"
    prop["rolled_back_ts"] = _now()
    s["history"].append({"ts": _now(), "id": prop["id"], "file": prop["file"],
                         "result": "ROLLED_BACK"})
    _save_state(s)
    return (f"✅ ROLLBACK — {prop['file']} purane version par wapas (backup se restore).\n"
            f"   OKTIMAS restart karne par asar hoga.")


def reject(pid):
    s = _load_state()
    prop = s["proposals"].get(_norm_pid(pid))
    if not prop:
        return f"❌ Proposal {pid} nahi mila"
    if prop["status"] in ("released", "rolled_back"):
        return f"❌ {prop['id']} already {prop['status']} — reject nahi hota"
    prop["status"] = "rejected"
    _save_state(s)
    return f"🗑️ {prop['id']} rejected — kuch apply nahi hua."


# ---------------------------------------------------------------
# REPORTS + ROUTER
# ---------------------------------------------------------------
def status_card():
    s = _load_state()
    props = s["proposals"]
    counts = {}
    for p in props.values():
        counts[p["status"]] = counts.get(p["status"], 0) + 1
    ctxt = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) or "koi nahi"
    return "\n".join([
        "🧬 SELF-EVOLUTION ENGINE v1.0 — 'khud behtar ho, provably safe tareeqe se'",
        f"   Proposals: {len(props)} ({ctxt})",
        f"   Releases: {len(s['releases'])} live | Core protected: {len(CORE_PROTECTED)} files",
        "   Loop: OBSERVE → HYPOTHESIZE → SANDBOX → VERIFY → APPROVE(hukam) → RELEASE → MONITOR → ROLLBACK",
        "   🚦 ORDER-GATE: sirf 'evolve apply <id>' — auto-apply KABHI nahi",
    ])


def _prop_line(prop):
    mark = {"pending": "⬜", "sandboxed": "🟨", "verified": "🟩", "released": "🚀",
            "rolled_back": "↩️", "rejected": "🗑️", "sandbox_failed": "❌",
            "verify_failed": "❌", "apply_failed": "❌",
            "auto_rolled_back": "🛑"}.get(prop["status"], "?")
    extra = ""
    if prop.get("verify_result"):
        extra = f" | golden {prop['verify_result']}"
    return f"   {mark} {prop['id']} [{prop['status']}]{extra} — {prop['file']}: {prop['title']}"


def list_proposals():
    s = _load_state()
    if not s["proposals"]:
        return "📋 Koi proposal nahi. Shuru: 'evolve propose planner.py | title | why'"
    order = ["pending", "sandboxed", "verified", "released", "auto_rolled_back",
             "rolled_back", "sandbox_failed", "verify_failed", "apply_failed", "rejected"]
    props = sorted(s["proposals"].values(),
                   key=lambda p: (order.index(p["status"]) if p["status"] in order else 99,
                                  p["id"]))
    lines = [f"📋 EVOLVE PROPOSALS — {len(props)} total:"]
    lines += [_prop_line(p) for p in props[:20]]
    lines.append("   💡 Flow: sandbox <id> → verify <id> → apply <id> (hukam) / reject <id>")
    return "\n".join(lines)


def show(pid):
    s = _load_state()
    prop = s["proposals"].get(_norm_pid(pid))
    if not prop:
        return f"❌ Proposal {pid} nahi mila"
    lines = [f"🔎 {prop['id']} [{prop['status']}] — {prop['file']}",
             f"   Title: {prop['title']}",
             f"   Why: {prop['why'] or '-'}",
             f"   Risk: {prop['risk']} | Created: {prop['created']}",
             f"   Instruction: {prop['instruction'][:160] or '-'}"]
    if prop.get("sandbox_stats"):
        lines.append(f"   Sandbox: {prop['sandbox_stats']['lines']} lines, "
                     f"{prop['sandbox_stats']['bytes']} bytes — PASS @ {prop.get('sandbox_ts', '')}")
    if prop.get("verify_result"):
        lines.append(f"   Verify: golden {prop['verify_result']} @ {prop.get('verify_ts', '')}")
    if prop.get("verify_err"):
        lines.append(f"   Error: {prop['verify_err'][:160]}")
    if prop.get("backup"):
        lines.append(f"   Backup: {prop['backup']}")
    return "\n".join(lines)


def core_report():
    lines = ["🔒 CORE-PROTECTED FILES — ye evolution se IMMUTABLE hain (Hassan ke hukam se bhi):"]
    for f, why in sorted(CORE_PROTECTED.items()):
        lines.append(f"   🔒 {f} — {why}")
    lines.append("   (ye guard runtime par enforce hota hai — _safe_target)")
    return "\n".join(lines)


def history_report():
    s = _load_state()
    lines = ["📜 EVOLVE HISTORY:"]
    if s["releases"]:
        for r in s["releases"][-10:]:
            lines.append(f"   🚀 {r['ts']} {r['id']} {r['file']} "
                         f"({r.get('hash_before')}→{r.get('hash_after')}) golden {r.get('golden')} "
                         f"by {r.get('released_by', '?')}")
    for h in s["history"][-10:]:
        lines.append(f"   ↩️ {h['ts']} {h['id']} {h['file']} — {h['result']}"
                     + (f" ({h.get('golden')})" if h.get("golden") else ""))
    if len(lines) == 1:
        lines.append("   (khaali — abhi koi release/rollback nahi)")
    return "\n".join(lines)


HELP = """🧬 SELF-EVOLUTION ENGINE — commands:
   evolve status                        — engine state (proposals/releases)
   evolve observe                       — failure signals digest (zero-LLM)
   evolve propose <file> | <title> | <why>   — manual proposal
   evolve hypothesize <file>            — LLM se 2-4 upgrade proposals
   evolve list                          — sab proposals
   evolve show <SE-001>                 — proposal detail
   evolve sandbox <id>                  — compile gates (temp par, live untouched)
   evolve verify <id>                   — FULL golden suite naye code par (dry-run)
   evolve apply <id>                    — 🚦 HUKAM GATE: release + backup + provenance
   evolve monitor                       — release ke baad regression check
   evolve rollback <id>                 — backup se purge version restore
   evolve reject <id>                   — proposal khatam
   evolve core                          — core-protected files list
   evolve history                       — releases/rollbacks log
   evolve help                          — yeh help"""


def evolve_command(text):
    t = (text or "").strip()
    m = re.match(r"^(?:evolve|self[-\s]?evolution|self[-\s]?evolve)\b\s*(.*)$", t, re.I)
    if not m:
        return None
    rest = (m.group(1) or "").strip()
    low = rest.lower()
    if not rest or low in ("status", "stats"):
        return status_card()
    if low in ("help", "?", "commands"):
        return HELP
    if low in ("observe", "signals", "health"):
        return observe()
    if low in ("core", "protected"):
        return core_report()
    if low in ("list", "proposals", "pending"):
        return list_proposals()
    if low in ("monitor", "check"):
        return monitor()
    if low in ("history", "log", "releases"):
        return history_report()
    m2 = re.match(r"^propose\s+(.+)$", rest, re.I)
    if m2:
        parts = [x.strip() for x in m2.group(1).split("|")]
        return propose(parts[0],
                       parts[1] if len(parts) > 1 else "",
                       parts[2] if len(parts) > 2 else "")
    m3 = re.match(r"^(?:hypothesize|suggest|ideas|banao)\s+(\S+)$", low)
    if m3:
        return hypothesize(m3.group(1))
    m4 = re.match(r"^(sandbox|verify|apply|rollback|show|reject)\s+(SE-?\d+|\d+)$", low, re.I)
    if m4:
        cmd, pid = m4.group(1).lower(), _norm_pid(m4.group(2))
        return {"sandbox": sandbox, "verify": verify, "apply": apply_proposal,
                "rollback": rollback, "show": show, "reject": reject}[cmd](pid)
    return f"❌ Samjha nahi: 'evolve {rest}'\n{HELP}"


# ---------------------------------------------------------------
# SELF TEST (20 checks, zero-LLM, fully sandboxed)
# ---------------------------------------------------------------
def self_test():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), str(detail)[:90]))

    td = tempfile.mkdtemp(prefix="okt_evo_selftest_")
    old_state, old_backup, old_runner = STATE_FILE, BACKUP_DIR, _GOLDEN_RUNNER
    globals()["STATE_FILE"] = os.path.join(td, "state.json")
    globals()["BACKUP_DIR"] = os.path.join(td, "backups")
    target = os.path.join(BRAIN, "_evo_selftest_target.py")
    ORIG = ("# selftest target\nVALUE = 1\n\n\ndef helper():\n"
            "    return VALUE\n")
    try:
        with open(target, "w", encoding="utf-8") as f:
            f.write(ORIG)

        # 1-2. core-protected + guards
        check("core-protected", all(k in CORE_PROTECTED for k in (
            "self_evo.py", "guardrails.py", "quality_engine.py", "master_brain.py"))
            and len(CORE_PROTECTED) >= 9, f"{len(CORE_PROTECTED)} files")
        p_ok, e1 = _safe_target("_evo_selftest_target.py")
        blocks = [
            _safe_target("guardrails.py")[0] is None,        # core
            _safe_target("../evil.py")[0] is None,           # traversal
            _safe_target("notes.txt")[0] is None,            # non-py
            _safe_target("tools/maps_engine.py")[0] is None,  # subfolder
            _safe_target("nope_missing.py")[0] is None,      # missing
            _safe_target("main.py")[0] is None,              # outside brain
        ]
        check("safe-target-guards", p_ok and all(blocks), f"allow={bool(p_ok)} blocks={sum(blocks)}/6")

        # 3. propose ok + reject bad target
        msg = propose("_evo_selftest_target.py", "Add cache", "performance", "low",
                      content=ORIG + "CACHE = {}\n")
        check("propose-ok", "SE-001" in msg and "ORDER-GATE" in msg)
        check("propose-reject-core", "❌" in propose("guardrails.py", "x", "y"))

        # 4. sandbox: syntax error -> fail, live untouched
        bad_src = "# broken file\nVALUE = 1\n\n\ndef broken():\n    x = (1 + \n    return x\n"
        propose("_evo_selftest_target.py", "bad", "", content=bad_src)
        bad_id = "SE-002"
        m = sandbox(bad_id)
        with open(target, encoding="utf-8") as f:
            live = f.read()
        check("sandbox-syntax-fail", "SANDBOX FAIL" in m and live == ORIG)

        # 5. sandbox: valid -> pass, live STILL untouched
        m = sandbox("SE-001")
        with open(target, encoding="utf-8") as f:
            live = f.read()
        check("sandbox-pass-live-untouched", "SANDBOX PASS" in m and live == ORIG)

        # 6. verify wrong phase refused
        check("verify-phase-guard", "sandbox pass karwao" in verify(bad_id))

        # 7. verify crash -> fail + live restored
        def runner_crash():
            raise RuntimeError("boom")
        globals()["_GOLDEN_RUNNER"] = runner_crash
        m = verify("SE-001")
        with open(target, encoding="utf-8") as f:
            live = f.read()
        check("verify-crash-restores", "VERIFY FAIL" in m and live == ORIG)

        # 8. sandbox again -> verify pass (fake golden) -> file STILL old after verify
        sandbox("SE-001")
        globals()["_GOLDEN_RUNNER"] = lambda: {"passed": 55, "total": 55}
        m = verify("SE-001")
        with open(target, encoding="utf-8") as f:
            live = f.read()
        check("verify-pass-dry-run", "VERIFIED" in m and "55/55" in m and live == ORIG)

        # 9. order-gate: apply on non-verified refused
        p2 = propose("_evo_selftest_target.py", "Add counter", "", content=ORIG + "N = 2\n")
        check("order-gate-refuse", "ORDER-GATE" in apply_proposal("SE-003"))

        # 10. apply verified -> released + live new + backup exists
        s = _load_state()
        s["proposals"]["SE-003"]["status"] = "verified"
        s["proposals"]["SE-003"]["content"] = ORIG + "N = 2\n"
        _save_state(s)
        m = apply_proposal("SE-003")
        with open(target, encoding="utf-8") as f:
            live_new = f.read()
        s = _load_state()
        prop3 = s["proposals"]["SE-003"]
        bk_exists = prop3.get("backup") and os.path.exists(os.path.join(BASE, prop3["backup"]))
        check("apply-released", "RELEASED" in m and live_new.endswith("N = 2\n")
              and bk_exists and len(s["releases"]) == 1
              and s["releases"][0]["hash_before"] != s["releases"][0]["hash_after"])

        # 11. monitor healthy
        check("monitor-healthy", "healthy" in monitor())

        # 12. rollback -> ORIG back
        m = rollback("SE-003")
        with open(target, encoding="utf-8") as f:
            live = f.read()
        check("rollback-restores", "ROLLBACK" in m and live == ORIG)

        # 13. auto-rollback on post-apply regression
        propose("_evo_selftest_target.py", "risky", "", content=ORIG + "R = 3\n")
        sandbox("SE-004")
        globals()["_GOLDEN_RUNNER"] = lambda: {"passed": 55, "total": 55}
        verify("SE-004")
        globals()["_GOLDEN_RUNNER"] = lambda: {"passed": 40, "total": 55}
        m = apply_proposal("SE-004")
        with open(target, encoding="utf-8") as f:
            live = f.read()
        check("auto-rollback-regression", "AUTO-ROLLBACK" in m and live == ORIG
              and _load_state()["proposals"]["SE-004"]["status"] == "auto_rolled_back")

        # 14. reject + phase guard after reject
        m = reject("SE-002")
        check("reject", "rejected" in m and "phase me nahi" in sandbox("SE-002"))

        # 15. router renders + None for normal chat
        r = evolve_command
        check("router-core", "SELF-EVOLUTION ENGINE" in r("evolve status")
              and "CORE-PROTECTED" in r("evolve core")
              and "PROPOSALS" in r("evolve list")
              and "commands" in r("evolve help")
              and "EVOLVE OBSERVE" in r("evolve observe")
              and r("aaj mausam kaisa hai") is None,
              "status/core/list/help/observe + None")
        m = r("evolve propose _evo_selftest_target.py | via router | test")
        pid_r = None
        for k in _load_state()["proposals"]:
            if "via router" in _load_state()["proposals"][k]["title"]:
                pid_r = k
        check("router-propose", "Proposal" in m and pid_r is not None)
        check("router-prefix-variants",
              "SELF-EVOLUTION ENGINE" in r("self evolve status")
              and r("my self evolve thing") is None
              and "SELF-EVOLUTION ENGINE" in r("self-evolution status"),
              "'self evolve' + 'self-evolution' catch; mid-text None")

        # 16. persistence
        with open(STATE_FILE, encoding="utf-8") as f:
            saved = json.load(f)
        check("persistence", len(saved["proposals"]) >= 5 and saved["next_id"] >= 6)
        check("status-card", "Proposals:" in status_card() and "Releases:" in status_card())
        check("history-report", "EVOLVE HISTORY" in history_report())
    finally:
        globals()["STATE_FILE"] = old_state
        globals()["BACKUP_DIR"] = old_backup
        globals()["_GOLDEN_RUNNER"] = old_runner
        try:
            os.unlink(target)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _, ok, _ in results if ok)
    lines = [f"🧬 SELF-EVOLUTION SELF-TEST — {passed}/{len(results)} PASS"]
    for name, ok, detail in results:
        lines.append(f"   {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return passed, len(results), lines
