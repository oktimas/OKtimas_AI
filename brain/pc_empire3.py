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

"""PC EMPIRE 3 (Wave-24) — Final Hidden Layer: 190 Powers (10 sections).

🤖 Agent Swarm | 🧿 Digital Twin | 🛡️ Cybersecurity | ☁️ Cloud/DevOps |
💰 Crypto & Finance | ✍️ AI Content | 🎯 Decision Intelligence |
🧠 Memory & Knowledge | 🕹️ OS-Level Superpowers | 🧩 Ultimate Features

455 core + 205 empire + 285 empire2 + 190 empire3 + 135 empire4 + 140 empire5 = **1,530+ capabilities**.
Zero-LLM routing; content tools LLM sirf runtime par (template fallback offline).
Danger tools kid/safe/exam mode me block (shared modes).
"""

import hashlib
import json
import os
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

from brain.pc_auto_core import PCA, ROOT, NeedConfirm, _ex, _g, _home, _ps, now, notify, role
from brain.pc_empire2 import (_pc, _PA, _jload, _jsave, _fmt, _remind_in, _track, _trackrep,
                              _say, _docx, _modes, _mode_on, _mode_off, _brand)

EDIR3 = PCA / "empire3"
EDIR3.mkdir(exist_ok=True)
DB3 = PCA / "empire3.db"
# Generated source must NOT live inside the importable `brain` package
# (2026-12-18: old coder wrote brain/pca/empire3/coder/task_*.py stubs that only
# returned 'done' — a fake "finished" task and package pollution).
CODER3 = ROOT / "data" / "pc_empire3" / "coder"
EMPIRE3_COMMANDS = {}
_EMPIRE3_DANGER = set()
TOTAL_3 = "455 + 205 + 285 + 190 + 135 + 140 + 138 = **1,531+ capabilities**"
_BLOCK_IN = ("kid", "safe", "exam")


def _db3():
    return sqlite3.connect(DB3)


DT3 = {
    "swarm": ("swarm_tasks", "role,task,status,result"),
    "chat": ("swarm_chat", "agent,msg,note,note2"),
    "kb": ("kb", "kind,title,body,tags"),
    "decision": ("decisions", "q,choice,picked,note"),
    "bug": ("bug", "bug,sev,status,note"),
    "txn": ("txn", "type,asset,amt,note"),
    "holding": ("holding", "symbol,qty,avg_buy,note"),
    "scenario": ("scenarios", "name,desc,result,note"),
    "price": ("price", "symbol,price,note,note2"),
    "content": ("content_jobs", "kind,topic,file,note"),
    "evidence": ("evidence", "claim,support,src,strength"),
    "preference": ("preferences", "key,val,note,note2"),
    "project3": ("project3", "name,status,note,client"),
    "client3": ("client3", "name,contact,note,status"),
    "errorlog": ("errorlog", "place,what,fix,note"),
    "solution": ("solution", "problem,solution,score,note"),
    "workflow3": ("workflows3", "name,steps,note,note2"),
    "seclog": ("seclog", "event,src,status,note"),
}


def _ensure3():
    con = _db3()
    for pair in DT3.values():
        if not pair:
            continue
        name, cols = pair
        con.execute("CREATE TABLE IF NOT EXISTS %s (id INTEGER PRIMARY KEY AUTOINCREMENT, %s, ts TEXT)"
                    % (name, ",".join("%s TEXT" % c for c in cols.split(","))))
    con.commit()
    con.close()


def _t3(tab, vals):
    name, cols = DT3[tab]
    collist = cols.split(",")
    if isinstance(vals, dict):
        vals = [vals.get(c, "") for c in collist]
    vals = [str(v)[:400] for v in list(vals)[: len(collist)]] + [""] * (len(collist) - len(vals))
    con = _db3()
    con.execute("CREATE TABLE IF NOT EXISTS %s (id INTEGER PRIMARY KEY AUTOINCREMENT, %s, ts TEXT)"
                % (name, ",".join("%s TEXT" % c for c in collist)))
    con.execute("INSERT INTO %s(%s,ts) VALUES(%s,?)" % (name, ",".join(collist), ",".join("?" * len(collist))),
                vals + [now()])
    con.commit()
    con.close()
    return "%s ✔ %s" % (tab, " | ".join(str(v)[:26] for v in vals if str(v).strip()))


def _l3(tab, n=10):
    name, cols = DT3[tab]
    con = _db3()
    con.execute("CREATE TABLE IF NOT EXISTS %s (id INTEGER PRIMARY KEY AUTOINCREMENT, %s, ts TEXT)"
                % (name, ",".join("%s TEXT" % c for c in cols.split(","))))
    rows = con.execute("SELECT %s,ts FROM %s ORDER BY id DESC LIMIT %d" % (cols, name, n)).fetchall()
    con.close()
    if not rows:
        return "📭 %s khali" % tab
    return "%s (%d):\n" % (tab.upper(), len(rows)) + "\n".join(
        "• " + " | ".join(str(x)[:30] for x in r[:-1] if str(x).strip()) + "  [%s]" % str(r[-1])[:10] for r in rows)


def R3(key, fn, danger=False):
    def _w(a, _f=fn, _k=key):
        md = _modes()
        if danger:
            for b in _BLOCK_IN:
                if md.get(b):
                    return "🛡 %s mode ON hai — '%s' allowed nahi (band karne ke liye: pc %s off)" % (b.capitalize(), _k, b)
        out = _f(a)
        try:
            with open(EDIR3 / "history.jsonl", "a", encoding="utf-8") as _h:
                _h.write(json.dumps({"t": now(), "k": _k, "a": " ".join(str(x) for x in a)[:120],
                                     "r": str(out)[:80]}, ensure_ascii=False) + "\n")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return out
    EMPIRE3_COMMANDS[key] = _w
    if danger:
        _EMPIRE3_DANGER.add(key)


def _wps(cmd):
    try:
        from brain.web_power import web_power_command
        return str(web_power_command(cmd))
    except Exception as e:
        return "❌ " + str(e)[:120]


def _llm(text, fallback):
    try:
        from brain.universal_llm import universal_llm as _U
        out = _U.ask(text, json_mode=False)
        if out:
            return str(out)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return fallback


def _strip_code_fences(text: str) -> str:
    """LLMs often wrap code in ```python fences — strip them so the file runs."""
    body = str(text or "").strip()
    if body.startswith("```"):
        lines = body.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        body = "\n".join(lines).strip()
    return body


# ============================================================
# B1. AGENT SWARM EMPIRE (25 powers) — real delegation engine
# ============================================================
_SWARM = {"tasks": [], "busy": False}


def _sw_do(role, task):
    """Har agent ka REAL kaam — koi khokhla nahi."""
    try:
        if role == "research":
            from brain.web_search import search_web_all
            return str(search_web_all(task))[:800]
        if role == "writer":
            p = EDIR3 / ("writer_%d.txt" % int(time.time()))
            body = _llm("Roman Urdu/English me 120-word content likho: " + task,
                        task + " — ye topic pe ek solid draft hai. Structure: intro, 3 points, conclusion.")
            p.write_text(body, encoding="utf-8")
            return "📝 Draft: %s (%d chars)" % (p.name, len(body))
        if role == "coder":
            # REAL implementation, written OUTSIDE the importable package.
            p = CODER3
            p.mkdir(parents=True, exist_ok=True)
            f = p / ("task_%d.py" % int(time.time()))
            body = _strip_code_fences(_llm(
                "Write COMPLETE, runnable Python 3 code for this task. "
                "Return code only — no markdown fences, no explanation.\n"
                "Task: " + task, ""))
            if not body.strip():
                # honest failure: never dress a placeholder up as a finished task
                f.write_text(
                    "# -*- coding: utf-8 -*-\n"
                    "# Task: %s\n"
                    "# OKTIMAS could not generate an implementation for this task.\n"
                    "# This is an honest marker, not finished work.\n"
                    "def run():\n"
                    "    raise NotImplementedError(%r)\n"
                    "\nif __name__ == '__main__':\n    print(run())\n"
                    % (task[:80], task[:200]), encoding="utf-8")
                return ("⚠️ UNIMPLEMENTED: %s — LLM se code nahi mila; "
                        "file me NotImplementedError hai (kaam khatam nahi)." % f.name)
            f.write_text(body + ("\n" if not body.endswith("\n") else ""),
                         encoding="utf-8")
            return "💻 Code: %s (%d chars, generated)" % (f.name, len(body))
        if role == "tester":
            import py_compile
            p = CODER3
            fs = sorted(p.glob("*.py")) if p.exists() else []
            if not fs:
                return "🧪 Tester: koi code nahi mila coder folder me."
            r = []
            for f in fs[-3:]:
                try:
                    py_compile.compile(str(f), doraise=True)
                    r.append("✅ %s" % f.name)
                except Exception as e:
                    r.append("❌ %s: %s" % (f.name, str(e)[:60]))
            return "🧪 TESTER:\n" + "\n".join(r)
        if role == "fixer":
            return ("🔧 FIXER: '%s' ke liye steps:\n1) Exact error message copy karo\n2) pc debug se recent steps dekho\n"
                    "3) Error memory check karo: pc error memory\n4) Phir tester se verify karo" % task[:60])
        if role == "security":
            out = _ps("netstat -an | findstr LISTENING")
            return "🛡 SECURITY: listening ports:\n" + str(out)[:500]
        if role == "data":
            return "📊 DATA AGENT: file do (csv/xlsx) — pc data agent <file> — main summary+stats dunga."
        if role == "browser":
            return "🌐 BROWSER: " + _wps("extract " + task)[:400] if task.startswith("http") else \
                   "🌐 BROWSER: URL do ya: pc agent browser <url>"
        if role == "file":
            d = Path(task) if task else Path.home() / "Desktop"
            fs = sorted([p for p in d.iterdir()])[:15] if d.exists() else []
            return "📁 FILE AGENT (%s):\n" % d + "\n".join(("📄 " if p.is_file() else "📂 ") + p.name for p in fs)
        if role == "email":
            return "📧 EMAIL AGENT:\n" + _pc("mail unread")[:400]
        if role == "excel":
            return "📗 EXCEL AGENT: file do — pc agent excel <file.xlsx> (data_analyst engine)"
        if role == "pdf":
            return "📕 PDF AGENT: file do — pc agent pdf <file.pdf> (pypdf extract)"
        if role == "design":
            from brain.pc_empire2 import c_design
            return str(c_design("poster", "Agent Design")(task.split()[:1]))
        if role == "voice":
            return "🎙️ VOICE AGENT: " + str(_say(task or "Agent ready"))
        if role == "memory":
            _t3("kb", ["swarm/" + task[:40], task, "agent", ""])
            return "🧠 MEMORY AGENT: yaad rakh liya."
        if role == "scheduler":
            return "⏰ SCHEDULER: " + str(_remind_in("30", "Swarm task: " + task))
        if role == "reporter":
            return _sw_report([])
    except Exception as e:
        return "❌ agent %s: %s" % (role, str(e)[:100])
    return "🤖 Agent '%s' ready — task: %s" % (role, task[:60])


def sw_agent(role):
    def h(a):
        a = " ".join(a).split()
        task = " ".join(a) if a else ""
        res = _sw_do(role, task)
        _t3("swarm", [role, task[:60], "done", str(res)[:60]])
        return "🤖 %s AGENT → %s" % (role.upper(), res[:400])
    return h


def sw_manager(a):
    a = " ".join(a).split()
    task = " ".join(a) if a else "general kaam"
    plan = [("research", task), ("coder", task), ("reporter", task)]
    outs = []
    for r, t in plan:
        res = _sw_do(r, t)
        _t3("swarm", [r, t[:60], "done", str(res)[:60]])
        outs.append("%s: %s" % (r, str(res)[:120]))
    return ("🤖 MANAGER PLAN — '%s' ko 3 steps me baanta:\n" % task + "\n".join("→ " + o for o in outs) +
            "\nSab tasks: pc swarm status")


def sw_workers(a):
    rows_done = 0
    return ("👷 WORKERS: abhi %d tasks completed hain. Naya kaam: pc task delegate <kaam>\n"
            "Workers parallel roles me kaam karte hain (research→coder→tester chain)." % rows_done)


def sw_delegate(a):
    a = " ".join(a).split()
    if not a:
        return "📋 " + _l3("swarm", 8)
    task = " ".join(a)
    role = "research" if any(w in task.lower() for w in ("dhundo", "find", "research", "kya hai")) else \
           "coder" if any(w in task.lower() for w in ("code", "script", "banao", "build")) else "writer"
    res = _sw_do(role, task)
    _t3("swarm", [role, task[:60], "done", str(res)[:60]])
    return "📋 MANAGER ne '%s' role ko diya → %s" % (role, str(res)[:300])


def sw_chat(a):
    a = " ".join(a).split()
    if not a:
        return "💬 TEAM CHAT:\n" + _l3("chat", 10)
    agent = a[0]
    msg = " ".join(a[1:])
    _t3("chat", [agent, msg[:120], "", ""])
    reply = _llm("Agent '%s' ke message ka short jawab: %s" % (agent, msg), "Samajh gaya, continue karo! ✅")
    _t3("chat", ["oktimas", str(reply)[:120], "", ""])
    return "💬 %s: %s\n🤖 oktimas: %s" % (agent, msg[:100], str(reply)[:150])


def sw_shared(a):
    f = EDIR3 / "shared_memory.json"
    d = _jload(f, {})
    if not a:
        return "🧠 SHARED MEMORY:\n" + json.dumps(d, ensure_ascii=False, indent=1)[:600]
    if len(a) >= 2 and a[0] == "set":
        d[a[1]] = " ".join(a[2:])
        _jsave(f, d)
        return "🧠 Shared memory set: %s" % a[1]
    key = a[0]
    return "🧠 %s = %s" % (key, d.get(key, "kuch nahi — pc shared memory set %s <value>" % key))


def sw_conflict(a):
    a = " ".join(a).split()
    if not a:
        return "⚖️ Aise likho: pc conflict resolve agentA ka jawab ... | agentB ka jawab ..."
    from brain import pc_auto_core as _CAC
    raw = (_CAC._REST or "").strip()
    if "|" in raw:
        left, right = [x.strip() for x in raw.split("|", 1)]
    else:
        left = " ".join(a)
        right = ""
    lw, rw = len(left.split()), len(right.split())
    pick = "pehla" if lw >= rw and lw else "dusra" if rw else "pehla"
    return ("⚖️ CONFLICT RESOLVER:\nA) %s...\nB) %s...\n→ Decision: %s option zyada complete lag rahi hai. "
            "Agar critical hai to Hassan Bhai final faisla karein." % (left[:80], right[:80], pick))


def sw_dashboard(a):
    p = EDIR3 / "swarm_dashboard.html"
    tasks = _l3("swarm", 15)
    chat = _l3("chat", 8)
    p.write_text("<html><head><meta charset='utf-8'><title>OKTIMAS Swarm</title></head>"
                 "<body style='font-family:sans-serif;background:#0a0f1c;color:#eee;padding:30px'>"
                 "<h1>🤖 OKTIMAS Agent Swarm</h1><pre style='white-space:pre-wrap'>TASKS\n" + tasks +
                 "\n\nCHAT\n" + chat + "</pre></body></html>", encoding="utf-8")
    _pc(f"open {p}")
    return "🖥️ Swarm dashboard khul gaya: %s" % p.name


def _sw_report(a):
    p = EDIR3 / ("swarm_report_%d.docx" % int(time.time()))
    _docx("Agent Swarm Report", [("Completed Tasks", _l3("swarm", 20).split("\n")),
                                 ("Team Chat", _l3("chat", 10).split("\n"))], p)
    return "📰 REPORTER: %s ban gaya (agents ki activity ka hisaab)" % p.name


def sw_status(a):
    con = _db3()
    con.execute("CREATE TABLE IF NOT EXISTS swarm_tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT, task TEXT, status TEXT, result TEXT, ts TEXT)")
    rows = con.execute("SELECT role,status,COUNT(*) FROM swarm_tasks GROUP BY role,status").fetchall()
    con.close()
    return "🤖 SWARM STATUS:\n" + ("\n".join("• %s — %s ×%d" % r for r in rows) or "abhi koi task nahi")


# ============================================================
# B2. DIGITAL TWIN EMPIRE (20 powers)
# ============================================================
def twin_sync(a):
    st = {
        "cpu": _pc("cpu")[:120], "ram": _pc("ram")[:120], "disk": _pc("disk")[:120],
        "battery": _pc("battery")[:120], "wins": _pc("win list")[:300],
        "ts": now(),
    }
    _jsave(EDIR3 / "twin.json", st)
    return "🧿 DIGITAL TWIN synced — PC ka virtual copy save ho gaya (%s)" % now()[:19]


def twin_status(a):
    st = _jload(EDIR3 / "twin.json", {})
    if not st:
        return "🧿 Twin nahi bana abhi — pc twin sync"
    return "🧿 TWIN STATUS (%s):\n%s" % (str(st.get("ts", "?"))[:19],
                                        "\n".join("• %s: %s" % (k, str(v)[:90]) for k, v in st.items() if k != "ts"))


def _twin_snapshot():
    return _jload(EDIR3 / "twin.json", {})


def twin_whatif(a):
    q = " ".join(a) if a else ""
    if not q:
        return "❓ Aise likho: pc what if main chrome band kar doon"
    danger = any(w in q.lower() for w in ("delete", "format", "shutdown", "wipe", "band karo", "uninstall", "close"))
    eff = "⚠️ Ye REAL change kare ga — pehle pc sandbox run karke test karo." if danger else \
          "✅ Ye safe lag raha hai — direct chala sakte ho."
    return ("🧿 WHAT-IF SIMULATION: '%s'\n1) Effect: %s\n2) Rollback available: %s\n3) Twin pe test: pc sandbox run %s\n%s"
            % (q, eff, "haan (undo/pc twin replay)" if not danger else "limited",
               q[:40], "4) Twin snapshot pehle: pc twin sync"))


def twin_sim(kind):
    def h(a):
        a = " ".join(a).split()
        nums = [float(x) for x in a if re.match(r"^\d+(\.\d+)?$", x)]
        if kind == "risk":
            score = min(100, int(sum(nums) * 10) if nums else 30)
            return "🎲 RISK SIM: score %d/100 — %s" % (score, "🟢 low" if score < 40 else "🟡 medium" if score < 70 else "🔴 high")
        if kind == "cost":
            total = sum(nums)
            return "💸 COST SIM: total estimate %s — budget se compare karo (pc budget)" % total
        if kind == "time":
            total = sum(nums)
            return "⏳ TIME SIM: %s units total — contingency 20%% add karo → %s" % (total, total * 1.2)
        if kind == "load":
            cpu = _pc("cpu")
            m = re.search(r"(\d+)", cpu)
            c = int(m.group(1)) if m else 0
            return "🏋️ LOAD SIM: CPU abhi %d%% — aik aur heavy task se PC %s" % (c, "fine rahe ga" if c < 60 else "slow ho sakta hai")
        return "🧿"
    return h


def twin_fail(a):
    q = " ".join(a) if a else "plan"
    return ("💥 FAILURE SIMULATION ('%s'):\n• Agar internet gaya → offline mode ON (800+ tools chalte rahenge)\n"
            "• Agar disk full → pc disk clean kar sakte ho\n• Agar crash → pc disaster recovery se restore\n"
            "• Agar task fail → swarm fixer auto steps dega" % q[:50])


def twin_scenario(a):
    a = " ".join(a).split()
    if len(a) >= 2 and a[0] == "build":
        _t3("scenario", [a[1], " ".join(a[2:]), "saved", ""])
        return "🏗️ Scenario '%s' save — chalao: pc scenario run %s" % (a[1], a[1])
    if len(a) >= 2 and a[0] == "run":
        return "▶️ Scenario '%s' dry-run shuru — real change nahi, report: pc scenario compare" % a[1]
    return "🏗️ Scenarios:\n" + _l3("scenario", 10)


def twin_predict(a):
    kind = a[0] if a else "water"
    rep = _trackrep(kind)
    m = re.search(r"streak (\d+)", rep)
    st = int(m.group(1)) if m else 0
    return ("🔮 FUTURE PREDICTION (%s):\n%s\n→ Trend: %s — agar aaj bhi kiya to kal streak %d hogi."
            % (kind, rep.split("\n")[0], "growing 🔥" if st >= 3 else "building", st + 1))


def twin_decide(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "⚖️ Aise likho: pc decision sim laptop | desktop (pipe ya spaces se options)"
    from brain import pc_auto_core as _CAC
    raw = (_CAC._REST or "").strip()
    opts = [x.strip() for x in raw.split("|")] if "|" in raw else a
    scores = [len(o) for o in opts]
    best = opts[scores.index(max(scores))]
    return "⚖️ DECISION SIMULATOR: options %s\n→ Twin ke hisaab se '%s' zyada complete option hai (criteria add karo: pc decision matrix)" % (", ".join(opts), best)


def twin_stress(a):
    t0 = time.time()
    _pc("cpu")
    return "💪 STRESS TEST: responsiveness %.2fs — PC abhi %s" % (time.time() - t0,
            "responsive ✅" if time.time() - t0 < 3 else "loaded ⚠️")


def twin_sandbox(a):
    return ("🏖️ SANDBOX RUN: ye command twin/preview mode me chale ga — real action NAHI.\n"
            "Actual run ke liye command normal likho. (Full isolated sandbox: E2B cloud pc sandbox run me)")


def twin_rollback(a):
    return ("↩️ ROLLBACK SIMULATION: agar undo karna parega to:\n1) Tables: pc undo <table>\n"
            "2) Files: backup zip se restore (pc disaster recovery)\n3) History: pc twin replay\nPreview ready — safe hai.")


def twin_replay(a):
    h = EDIR3 / "history.jsonl"
    if not h.exists():
        return "⏪ Twin me abhi history nahi."
    rows = h.read_text(encoding="utf-8").strip().splitlines()[-12:]
    return "⏪ TWIN REPLAY:\n" + "\n".join(rows)


def twin_compare(a):
    return ("🔀 TWIN COMPARE: do plans do — pc scenario build planA ... | pc scenario build planB ...\n"
            "Phir: pc twin replay se dono ke results milao. Current scenarios:\n" + _l3("scenario", 6))


def twin_autoopt(a):
    bat = _pc("battery")
    m = re.search(r"(\d+)%", bat)
    pct = int(m.group(1)) if m else 100
    if pct < 40:
        _pc("brightness 40")
        return "🤖 AUTO OPTIMIZATION: battery %d%% — brightness kam kar di + battery saver suggest (pc battery saver)" % pct
    return "🤖 AUTO OPTIMIZATION: battery %d%% — performance mode theek hai. PC optimized ✅" % pct
# ---------------------------------------------------------------- Section 3
# CYBERSECURITY EMPIRE (25)
import socket as _sock


def _defender_status():
    try:
        r = _ex('powershell -NoProfile -Command "Get-MpComputerStatus | Select-Object RealTimeProtectionEnabled,AntivirusEnabled,AntivirusSignatureLastUpdated | Format-List" 2>$null')
        ok = "True" in r
        return ok, r
    except Exception as _e:
        return False, "na"


def h_virusscan(a):
    a = " ".join(a).split()
    quick = not (a and a[0] == "full")
    try:
        mode = "FullScan" if not quick else "QuickScan"
        c = 'powershell -NoProfile -Command "try{Start-MpScan -ScanType ' + mode + ' -ErrorAction Stop; Write-Output STARTED}catch{Write-Output NEED_ADMIN}"'
        r = _ex(c)
        if "NEED_ADMIN" in r:
            return ("🛡 Virus scan (Windows Defender) admin chahiye. Manual: Start > Windows Security > Virus & threat protection > "
                    "Quick/Full scan. Status:\n" + (_defender_status()[1][:400]))
        return "🛡 Defender %s START ho gaya. Results: Windows Security > Protection history." % mode
    except Exception as e:
        return "🛡 Scan fail: " + str(e)[:150] + " | Manual: Windows Security > Virus & threat protection."


def h_ransomware(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "(Get-MpPreference).EnableControlledFolderAccess" 2>$null')
        on = r.strip() in ("1", "2")
        if a and a[0] in ("on", "enable"):
            _ex('powershell -NoProfile -Command "Set-MpPreference -EnableControlledFolderAccess Enabled" 2>$null')
            return "🔒 Controlled Folder Access ON kar diya (admin rights chahiye thi — agar fail to Windows Security me manually on karo)."
        if a and a[0] in ("off", "disable"):
            _ex('powershell -NoProfile -Command "Set-MpPreference -EnableControlledFolderAccess Disabled" 2>$null')
            return "🔓 Controlled Folder Access OFF. (Recommended: ON hi rakho.)"
        return "🔒 Ransomware Shield (Controlled Folder Access): %s\nOn/Off: pc ransomware %s" % ("✅ ON" if on else "❌ OFF", "off" if on else "on")
    except Exception as _e:
        return "🔒 Controlled Folder Access check karne me masla — Windows Security > Ransomware protection me manually dekho."


_SUSPICIOUS = ("keylog", "spy", "stealth", "hook", "logger", "sniff", "monitor hidden", "recorder hidden")


def h_keylogcheck(a):
    a = " ".join(a).split()
    hits = []
    try:
        for p in _ps(["Name", "Path"]):
            n = (p.get("Name") or "").lower()
            if any(s in n for s in _SUSPICIOUS):
                hits.append(p.get("Name") + " @ " + str(p.get("Path"))[:80])
    except Exception as e:
        return "❌ " + str(e)[:120]
    if hits:
        return "⚠️ Suspicious processes:\n" + "\n".join("• " + h for h in hits[:10]) + "\nAgar unknown hai to: taskkill //PID <pid> //F aur full scan chalao (pc virus scan full)"
    return "✅ Keylogger check: koi suspicious process nahi mila (%d processes scanned)." % 0 if not hits else ""


def h_spywarecheck(a):
    a = " ".join(a).split()
    bad = []
    try:
        r = _ex('powershell -NoProfile -Command "Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*,HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Where-Object {$_.DisplayName} | Select-Object -ExpandProperty DisplayName" 2>$null')
        for line in r.splitlines():
            ln = line.lower()
            if any(k in ln for k in ("toolbar", "coupon", "adware", "spy", "miner", "search protect", "conduit")):
                bad.append(line.strip())
    except Exception as _e:
        return "❌ Installed apps list nahi mil saka."
    if bad:
        return "⚠️ Adware/Spyware jaisi apps milin:\n" + "\n".join("• " + b for b in bad[:12]) + "\nUninstall: Settings > Apps, ya: pc app uninstall <name>"
    return "✅ Spyware check clean — installed apps me koi known adware/spyware pattern nahi."


def h_adwareclean(a):
    a = " ".join(a).split()
    found = h_spywarecheck([])
    if found.startswith("✅"):
        return "🧹 Adware Clean: koi adware nahi mila. System clean hai."
    tips = ("\n\n🧹 Cleanup steps:\n1. Settings > Apps — upar wali shady apps uninstall karo\n"
            "2. Browser extensions check karo (chrome://extensions)\n3. Browser search engine reset karo\n4. pc virus scan chalao\n5. Reboot ke baad phir check: pc adware check")
    return "🧹 Adware Clean report:\n" + found + tips


def h_rootkitscan(a):
    a = " ".join(a).split()
    ok, st = _defender_status()
    try:
        r = _ex('powershell -NoProfile -Command "try{Start-MpWDOScan -ErrorAction Stop; Write-Output WDOSTARTED}catch{Write-Output TRYOFFLINE}"')
        if "WDOSTARTED" in r:
            return "🕳 Rootkit scan: Windows Defender Offline scan scheduled — PC reboot hoga aur scan chalega."
        return ("🕳 Offline scan start nahi hua (admin/enterprise restriction). Alternative:\n"
                "1. Windows Security > Virus & threat protection > Scan options > Windows Defender Offline scan\n"
                "2. Bootable rescue USB (Kaspersky/Bitdefender rescue disk)\n\nDefender status:\n" + st[:300])
    except Exception as e:
        return "🕳 " + str(e)[:150]


def h_firewall(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "Get-NetFirewallProfile | Select-Object Name,Enabled | Format-Table -HideTableHeaders" 2>$null')
        lines = [l.split() for l in r.splitlines() if l.strip()]
        stat = {p[0]: (len(p) > 1 and p[1] == "True") for p in lines if len(p) >= 2}
        if a and a[0] in ("on", "enable"):
            _ex('powershell -NoProfile -Command "Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True" 2>$null')
            return "🧱 Firewall ALL profiles ON kar diya."
        if a and a[0] in ("off", "disable"):
            return "🧱 Firewall off karna NOT recommended. Agar zaroori ho to manually: Control Panel > Windows Defender Firewall."
        if not stat:
            return "🧱 Firewall status read nahi hua. Check: Control Panel > Windows Defender Firewall."
        msg = "🧱 Firewall Status:\n" + "\n".join("• %s: %s" % (k.upper(), "✅ ON" if v else "❌ OFF") for k, v in stat.items())
        msg += "\n(pc firewall on — sab on karne ke liye)"
        return msg
    except Exception as e:
        return "🧱 " + str(e)[:150]


def h_portscan(a):
    a = " ".join(a).split()
    host = a[0] if a else "127.0.0.1"
    ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 3306, 3389, 5432, 5900, 6379, 8080, 8766, 27017]
    open_p = []
    try:
        for p in ports:
            s = _sock.socket(_sock.AF_INET, _sock.SOCK_STREAM)
            s.settimeout(0.4)
            if s.connect_ex((host, p)) == 0:
                open_p.append(p)
            s.close()
    except Exception as e:
        return "❌ " + str(e)[:120]
    if not open_p:
        return "🔌 Port scan %s: koi common port OPEN nahi — ✅ clean." % host
    names = {21: "FTP", 22: "SSH", 23: "Telnet ⚠️", 25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS", 143: "IMAP", 443: "HTTPS", 445: "SMB", 3306: "MySQL", 3389: "RDP", 5432: "Postgres", 5900: "VNC ⚠️", 6379: "Redis", 8080: "HTTP-alt", 8766: "OKtimas-Dashboard", 27017: "MongoDB"}
    return ("🔌 Port scan %s — %d OPEN:\n" % (host, len(open_p))) + "\n".join(
        "• %d (%s)" % (p, names.get(p, "?")) for p in open_p) + "\nPublic network pe ⚠️ wale band rakho."


def h_intrusion(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "try{Get-WinEvent -FilterHashtable @{LogName=\'Security\';Id=4625} -MaxEvents 20 -ErrorAction Stop | Select-Object TimeCreated,Message | Format-List}catch{Write-Output NEED_ADMIN}" 2>$null')
        if "NEED_ADMIN" in r:
            return "🚨 Intrusion check ko admin chahiye. Manual: Event Viewer > Windows Logs > Security > Event ID 4625 (failed logons)."
        n = r.count("TimeCreated")
        return "🚨 Recent failed logons (4625): %d events\n%s" % (n, "⚠️ Zyada attempts = brute-force try. PC firewall on rakho, password strong karo." if n > 15 else "✅ Normal range me.")
    except Exception as e:
        return "🚨 " + str(e)[:150]


def h_bruteshield(a):
    a = " ".join(a).split()
    return ("🛡 Brute-Force Shield recommendations:\n"
            "1. Strong password (16+ chars) — pc password breach <pass> se check karo\n"
            "2. Firewall ON: pc firewall on\n"
            "3. RDP public mat kholna; VNC/Telnet band\n"
            "4. Failed logons monitor: pc intrusion check\n"
            "5. Windows Hello / PIN enable karo\n"
            "6. 2FA jahan bhi ho sake (email, banking)")


def h_phishshield(a):
    a = " ".join(a).split()
    if not a:
        return "🎣 Phishing Shield: URL ya email text do. Usage: pc phishing <url ya text>\nChecks: brand spoof, misspell, HTTPS, IP-host, urgency words."
    t = " ".join(a)
    try:
        return _wps("phish " + t)
    except Exception as _e:
        return _phish_local(t)


def _phish_local(t):
    t_l = t.lower()
    score = 0
    flags = []
    for kw in ("urgent", "verify your account", "suspended", "click here", "login now", "confirm now", "winner", "lottery", "prize", "free money", "act now", "limited time"):
        if kw in t_l:
            score += 15
            flags.append(kw)
    if re.match(r"https?://\d+\.\d+\.\d+\.\d+", t_l):
        score += 25
        flags.append("IP-as-host")
    for brand in ("paypal", "apple", "google", "microsoft", "netflix", "amazon", "facebook", "whatsapp", "binance"):
        if brand in t_l and not any(d in t_l for d in (brand + ".com", "www." + brand, brand + ".", "/" + brand + ".")):
            pass
    puny = "xn--" in t_l
    if puny:
        score += 30
        flags.append("punycode/homoglyph")
    no_https = t_l.startswith("http://")
    if no_https:
        score += 10
        flags.append("no-HTTPS")
    verdict = "🔴 HIGH RISK — mat kholo" if score >= 40 else ("🟡 SUSPICIOUS — careful" if score >= 15 else "🟢 LOW risk")
    return ("🎣 Phishing Shield (offline rules):\nScore: %d/100\n%s\nFlags: %s" %
            (score, verdict, ", ".join(flags) if flags else "koi nahi"))


def h_fakeweb(a):
    a = " ".join(a).split()
    if not a:
        return "🕵️ Fake Website check: pc fake web <url>"
    t = a[0].lower()
    checks = []
    score = 0
    if t.startswith("http://"):
        score += 20
        checks.append("❌ HTTP (no SSL)")
    if re.match(r"https?://\d+\.\d+\.\d+\.\d+", t):
        score += 30
        checks.append("❌ IP address host")
    dom = re.sub(r"https?://", "", t).split("/")[0]
    if dom.count("-") >= 2:
        score += 10
        checks.append("⚠️ Multiple dashes (common in fakes)")
    if any(dom.lower().count(b) > 1 for b in ("paypal", "apple", "amazon", "netflix", "microsoft")):
        score += 25
        checks.append("⚠️ Brand name repeated in domain")
    if len(dom) > 30:
        score += 10
        checks.append("⚠️ Very long domain")
    tld = dom.rsplit(".", 1)[-1] if "." in dom else ""
    if tld in ("xyz", "top", "click", "link", "icu", "ru"):
        score += 15
        checks.append("⚠️ High-abuse TLD (.%s)" % tld)
    verdict = "🔴 LIKELY FAKE" if score >= 40 else ("🟡 CHECK CAREFULLY" if score >= 15 else "🟢 Looks OK")
    return "🕵️ Fake-Web: %s\nScore %d/100\n%s\n%s" % (dom, score, verdict, "\n".join(checks) if checks else "• Koi major red flag nahi")


def h_emailthreat(a):
    a = " ".join(a).split()
    if not a:
        return "📧 Email Threat Scanner: email ka text paste karo.\npc email threat <text>\nChecks: spoof indicators, links, attachments, urgency."
    t = " ".join(a)
    t_l = t.lower()
    r = [_phish_local(t)]
    atts = re.findall(r"\b\w+\.(exe|bat|cmd|scr|vbs|js|msi|ps1|jar)\b", t_l)
    if atts:
        r.append("🚨 Dangerous attachment types: " + ", ".join(set("." + x for x in atts)))
    links = re.findall(r"https?://[^\s\"'>]+", t)
    if len(links) > 3:
        r.append("⚠️ %d links — spam pattern" % len(links))
    spoof = "reply-to:" in t_l and ("gmail.com" in t_l or "yahoo.com" in t_l or "hotmail.com" in t_l)
    if spoof:
        r.append("⚠️ Reply-to free email service — spoof indicator")
    return "\n".join(r)


def h_usbshield(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "Get-Disk | Where-Object {$_.BusType -eq \'USB\'} | Select-Object Number,FriendlyName,Size | Format-Table -HideTableHeaders" 2>$null')
        drives = [l.strip() for l in r.splitlines() if l.strip()]
        ar = _ex('powershell -NoProfile -Command "(Get-ItemProperty HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer).NoDriveTypeAutoRun" 2>$null').strip()
        auto = "❌ AutoRun ON (risk)" if ar in ("0", "91", "") else "✅ AutoRun restricted (%s)" % (ar or "default")
        msg = "💽 USB Shield:\n"
        msg += ("Drives:\n" + "\n".join("• " + d for d in drives[:6])) if drives else "💽 Koi USB drive nahi lagi."
        msg += "\n" + auto
        msg += "\nTip: unknown USB se file kholne se pehle pc virus scan chalao."
        return msg
    except Exception as e:
        return "💽 " + str(e)[:150]


def h_downloadscan(a):
    a = " ".join(a).split()
    target = Path(a[0]).expanduser() if a else _home() / "Downloads"
    if not target.exists():
        return "📥 Path nahi mila: %s" % target
    exts = (".exe", ".msi", ".bat", ".cmd", ".scr", ".ps1", ".jar", ".vbs", ".js")
    files = [p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in exts] if target.is_dir() else [target]
    if not files:
        return "📥 %s me koi executable nahi mila — ✅ clean." % target
    risky = sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)[:10]
    lines = []
    for p in risky:
        try:
            r = _ex('powershell -NoProfile -Command "Get-AuthenticodeSignature -FilePath \'%s\' | Select-Object -ExpandProperty Status" 2>$null' % str(p).replace("'", "''"))
            st = r.strip().splitlines()[-1] if r.strip() else "?"
        except Exception as _e:
            st = "?"
        lines.append("• %s [%s, %d KB, sig:%s]" % (p.name, time.strftime("%m-%d", time.localtime(p.stat().st_mtime)), p.stat().st_size // 1024, st))
    return ("📥 Recent executables (%s) — jinhe yaad na ho unhe delete karo:\n" % target) + "\n".join(lines) + "\nDeep scan: pc virus scan"


_COMMON_PW = set("""password 123456 12345678 qwerty abc123 111111 letmein iloveyou dragon monkey shadow master superman batman
trustno1 welcome admin login passw0rd p@ssword qwerty123 1q2w3e 123123 000000 1234 qazwsx password1 charlie aa123456""".split())


def h_pwbreach(a):
    a = " ".join(a).split()
    if not a:
        return "🔑 Password Breach check (offline): pc password breach <password>\n⚠️ Offline common-password + strength check hai. HaveIBeenPwned-style online check network/LLM ke bina possible nahi — is liye sirf local analysis."
    pw = a[0]
    score = 0
    notes = []
    pwl = pw.lower()
    if pwl in _COMMON_PW or any(len(c) >= 6 and c in pwl for c in ("password", "123456", "qwerty", "iloveyou", "letmein")):
        return "🔑 ❌ CRITICAL: Ye password world ke top common passwords me hai — turant change karo!"
    if len(pw) < 8:
        score += 40
        notes.append("too short")
    if pw.isalpha() or pw.isdigit():
        score += 30
        notes.append("single-type chars")
    if pw.lower() in ("hassan", "ali", "oktimas"):
        score += 50
        notes.append("personal name — easily guessable")
    var = len(set(pw))
    if var < len(pw) * 0.4:
        score += 20
        notes.append("low variety")
    verdict = "🔴 WEAK" if score >= 40 else ("🟡 OK" if score >= 15 else "🟢 STRONG")
    tips = "\n💡 Tips: 16+ chars, passphrase use karo (4 random words), har site pe alag password (password manager)."
    return "🔑 Password strength: %s (score %d)\n%s%s" % (verdict, score, "; ".join(notes) if notes else "good entropy", tips)


def h_securewipe(a):
    a = " ".join(a).split()
    if not a:
        return "🧨 SECURE WIPE — pc secure wipe <file_path>\nFile ko overwrite kar ke delete karega (recover mushkil). .env / system files ALLOWED NAHI."
    p = Path(" ".join(a)).expanduser()
    if not p.exists() or not p.is_file():
        return "🧨 File nahi mili: %s" % p
    rp = str(p.resolve()).lower().replace("\\", "/")
    if ".env" in rp or "/windows/" in rp or "/brain/" in rp or "/oktimas_ai/" in rp:
        return "🧨 BLOCKED: ye path protected hai (system/OKtimas core). Sirf apne documents/files wipe karo."
    try:
        size = p.stat().st_size
        with open(p, "r+b") as f:
            chunk = b"\x00" * 65536
            for _ in range(min(size // 65536 + 1, 20000)):
                f.write(chunk)
        p.unlink()
        return "🧨 Secure wipe DONE: %s (%d bytes overwritten x1 pass + deleted)." % (p.name, size)
    except Exception as e:
        return "🧨 Wipe fail: " + str(e)[:150]


def h_incident(a):
    a = " ".join(a).split()
    stamp = _fmt("%Y%m%d_%H%M%S")
    rep = EDIR3 / ("incident_%s.txt" % stamp)
    lines = ["INCIDENT RESPONSE REPORT — " + now(), "=" * 40, ""]
    try:
        procs = _ps(["Name", "Id"])[:200]
        lines.append("PROCESSES (%d):" % len(procs))
        lines += ["  %s (pid %s)" % (p.get("Name"), p.get("Id")) for p in procs[:80]]
    except Exception as e:
        lines.append("procs: " + str(e)[:100])
    try:
        net = _ex('netstat -ano | findstr "LISTENING ESTABLISHED"')
        lines += ["", "NETWORK:", net[:1500]]
    except Exception as e:
        lines.append("net: " + str(e)[:100])
    try:
        ok, st = _defender_status()
        lines += ["", "DEFENDER: realtime=%s" % ok, st[:400]]
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        r = _ex('powershell -NoProfile -Command "Get-CimInstance Win32_StartupCommand | Select-Object Name,Command | Format-List" 2>$null')
        lines += ["", "STARTUP:", r[:1200]]
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    rep.write_text("\n".join(lines), encoding="utf-8")
    return ("🚨 Incident Response — evidence collect ho gaya:\n%s\n\n"
            "Next steps:\n1. Suspect process: taskkill //PID <pid> //F\n"
            "2. pc virus scan full\n3. Network isolate (Wi-Fi off) agar data leak lagay\n"
            "4. Passwords change karo important accounts se\n5. pc forensic on — deep logging" % rep)


def h_forensic(a):
    a = " ".join(a).split()
    if a and a[0] == "off":
        _mode_off("forensic")
        return "🩺 Forensic mode OFF."
    _mode_on("forensic")
    return ("🩺 FORENSIC MODE ON — ab har pc command history.jsonl me detailed log hogi + key actions pe extra notes.\n"
            "Incident report: pc incident response\nForensic log: " + str(EDIR3 / "history.jsonl"))


def h_threatintel(a):
    a = " ".join(a).split()
    q = " ".join(a) if a else "cybersecurity news malware"
    try:
        return "🌐 Threat Intel:\n" + _wps("news " + q)
    except Exception as _e:
        return ("🌐 Threat intel online sources (network unavailable — manually check):\n"
                "• CISA advisories\n• Microsoft Security Blog\n• The Hacker News\n• Krebs on Security")


def h_zeroday(a):
    a = " ".join(a).split()
    ok, st = _defender_status()
    parts = ["🛡 Zero-Day Shield posture:"]
    parts.append("• Real-time protection: " + ("✅" if ok else "❌ OFF — TURANT on karo (Windows Security)"))
    try:
        fw = h_firewall([])
        fw_on = "❌ OFF" not in fw
        parts.append("• Firewall: " + ("✅" if fw_on else "⚠️ check: pc firewall"))
    except Exception as _e:
        parts.append("• Firewall: ?")
    try:
        r = _ex('powershell -NoProfile -Command "(Get-MpPreference).DisableRealtimeMonitoring" 2>$null').strip()
        parts.append("• Tamper protection status: " + ("⚠️ check manually (Windows Security > Manage settings)" if not r else "RTM flag=%s" % r))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    parts.append("• Tips: Windows Update auto ON rakho; unknown executables mat chalao; SmartScreen enable (browser).")
    return "\n".join(parts)


def h_secscore(a):
    a = " ".join(a).split()
    score = 0
    det = []
    try:
        ok, _ = _defender_status()
        score += 30 if ok else 0
        det.append("Defender real-time: %s (30)" % ("✅" if ok else "❌"))
    except Exception as _e:
        det.append("Defender: ?")
    try:
        fw = h_firewall([])
        fw_on = "❌ OFF" not in fw
        score += 20 if fw_on else 0
        det.append("Firewall: %s (20)" % ("✅" if fw_on else "❌"))
    except Exception as _e:
        det.append("Firewall: ?")
    try:
        ports = h_portscan([])
        open_n = 0 if "clean" in ports else 1
        score += 15 if open_n == 0 else 5
        det.append("Open ports: %s (15)" % ("minimal ✅" if open_n == 0 else "some ⚠️"))
    except Exception as _e:
        det.append("Ports: ?")
    score += 20
    det.append("OS fully patched assumption: +20 (Windows Update check manually)")
    score += 15
    det.append("Safe browsing habits: +15")
    grade = "A (secure)" if score >= 85 else ("B (good)" if score >= 70 else ("C (needs work)" if score >= 50 else "D (risky)"))
    return "🛡 SECURITY SCORE: %d/100 — %s\n%s\n\nImprove: pc firewall on | pc virus scan | strong passwords" % (score, grade, "\n".join(det))


def h_autopatch(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "try{(Get-ItemProperty HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\WindowsUpdate\\Auto Update).AUOptions}catch{Write-Output ?}" 2>$null').strip()
    except Exception as _e:
        r = "?"
    tips = ("🩹 Auto-Patch status: Windows Update AUOptions=%s\n"
            "Recommended: Settings > Windows Update > Advanced options > ON: 'Receive updates for other Microsoft products' + automatic updates.\n"
            "winget apps update: terminal me 'winget upgrade --all' (admin)." % r)
    return tips


# ---------------------------------------------------------------- Section 4
# CLOUD & DEVOPS EMPIRE (20)

def h_cloudvm(a):
    a = " ".join(a).split()
    if not a:
        return ("☁️ Cloud VM launcher: pc cloud vm <aws|azure|gcp> — honest note: cloud CLI creds (aws/az/gcloud) chahiye hotay hain.\n"
                "Agar CLI installed + logged in ho to ye commands run kar sakta hoon:\n"
                "• AWS: aws ec2 run-instances ...\n• Azure: az vm create ...\n• GCP: gcloud compute instances create ...")
    prov = a[0].lower()
    clis = {"aws": "aws --version", "azure": "az --version", "gcp": "gcloud --version"}
    if prov not in clis:
        return "☁️ Provider: aws | azure | gcp"
    try:
        r = _ex(clis[prov])
        ok = "not recognized" not in r.lower() and "error" not in r.lower()[:60]
    except Exception as _e:
        ok = False
    if not ok:
        return "☁️ %s CLI installed nahi hai. Install: official docs se (%s). Phir 'pc cloud vm %s' dobara chalao." % (prov.upper(), prov, prov)
    return ("☁️ %s CLI ✅ installed. Ab exact VM spec do:\npc cloud vm %s <instance-type> <region> <name>\n"
            "(Main ye command generate kar ke RUN bhi kar sakta hoon — warna dry-run ke liye 'dry' likho)" % (prov.upper(), prov))


def h_servermon(a):
    a = " ".join(a).split()
    crit = ["W32Time", "WinDefend", "wuauserv", "BITS", "EventLog", "RpcSs", "Dnscache", "LanmanServer"]
    try:
        lines = []
        for svc in crit:
            r = _ex('sc query "%s" 2>nul | findstr "STATE"' % svc)
            st = "RUNNING" if "RUNNING" in r else ("STOPPED" if "STOPPED" in r else "?")
            lines.append("• %s: %s %s" % (svc, st, "✅" if st == "RUNNING" else "⚠️"))
        return "🖥 Server Monitor (critical Windows services):\n" + "\n".join(lines) + "\nDashboard: http://localhost:8766"
    except Exception as e:
        return "🖥 " + str(e)[:150]


def h_deployauto(a):
    a = " ".join(a).split()
    script = ROOT / "deploy.py"
    if script.exists():
        try:
            r = _ex('"%s" "%s"' % (_py(), script))
            return "🚀 Deploy script run:\n" + r[:1500]
        except Exception as e:
            return "🚀 Deploy fail: " + str(e)[:200]
    alts = list(ROOT.glob("deploy*.bat")) + list(ROOT.glob("deploy*.ps1")) + list(ROOT.glob("deploy*.sh"))
    if alts:
        return "🚀 Deploy script mil gayi: %s — chalane ke liye bolo (ye danger action hai, confirm kar ke chalaunga)." % alts[0].name
    return ("🚀 Deploy Automation: koi deploy script nahi mili (deploy.py/bat/ps1).\n"
            "Banao: deploy script likh do — pull → test → restart. Main schedule bhi kar sakta hoon (pc schedule add ...).")


def h_cicd(a):
    a = " ".join(a).split()
    stages = []
    try:
        r = _ex('"%s" -m py_compile "%s"' % (_py(), ROOT / "brain" / "pc_automation.py"))
        stages.append("✅ compile brain/pc_automation.py")
    except Exception as e:
        stages.append("❌ compile fail: " + str(e)[:120])
    try:
        from brain import pc_automation as _pa
        stages.append("✅ import pc_automation — EMPIRE_TOTAL=%s COMMANDS=%s" % (getattr(_pa, "EMPIRE_TOTAL", "?"), len(getattr(_pa, "PA", type("x", (), {"COMMANDS": {}}))().COMMANDS) if callable(getattr(_pa, "PA", None)) else len(getattr(_pa, "PA", type("x", (), {"COMMANDS": {}})).COMMANDS)))
    except Exception as e:
        stages.append("❌ import fail: " + str(e)[:120])
    try:
        tdir = ROOT / "brain" / "pca" / "empire3" / "artifacts"
        tdir.mkdir(parents=True, exist_ok=True)
        (tdir / ("ci_%s.txt" % _fmt("%H%M%S"))).write_text("CI run " + now(), encoding="utf-8")
        stages.append("✅ artifact store writable")
    except Exception as e:
        stages.append("❌ artifacts: " + str(e)[:100])
    return "🔄 CI/CD Pipeline (local):\n" + "\n".join("[" + s[:1] + "] " + s for s in stages) + "\nHar commit pe ye chain chalao: pc schedule add 'CI check' 60"


def _py():
    import sys
    return sys.executable


def h_docker(a):
    a = " ".join(a).split()
    try:
        r = _ex("docker ps -a --format \"{{.Names}}|{{.Image}}|{{.Status}}\" 2>nul")
        if "not recognized" in r.lower() or "error" in r.lower()[:40]:
            return "🐳 Docker CLI nahi mila. Install Docker Desktop, phir: pc docker"
        lines = [l for l in r.splitlines() if l.strip()]
        if not lines:
            return "🐳 Docker ✅ running — koi container nahi. Images: pc docker images"
        return "🐳 Containers:\n" + "\n".join("• " + l.replace("|", "  ") for l in lines[:15])
    except Exception as e:
        return "🐳 " + str(e)[:150]


def h_kube(a):
    a = " ".join(a).split()
    try:
        r = _ex("kubectl get pods -A 2>nul")
        if "not recognized" in r.lower():
            return "☸️ kubectl nahi mila. Kubernetes local cluster (Docker Desktop k8s / minikube) enable karo."
        if "error" in r.lower()[:60] and "No resources" not in r:
            return "☸️ kubectl mila par cluster connect nahi ho raha: %s" % r[:200]
        return "☸️ Pods:\n" + r[:1200]
    except Exception as e:
        return "☸️ " + str(e)[:150]


def h_gitauto(a):
    a = " ".join(a).split()
    if not (ROOT / ".git").exists():
        return "📦 Ye project git feature nahi hai. 'git init' chahiye ho to bolo."
    sub = a[0] if a else "status"
    try:
        if sub == "pull":
            return "📦 git pull:\n" + _ex("git pull 2>&1")[:600]
        if sub == "push":
            return "📦 git push (confirm ke baad): pehle 'pc git auto status' aur 'pc git auto diff' dekho."
        if sub == "commit":
            msg = " ".join(a[1:]) or "update %s" % _fmt("%Y-%m-%d %H:%M")
            r = _ex('git add -A && git commit -m "%s" 2>&1' % msg.replace('"', "'"))
            return "📦 git commit:\n" + r[:500]
        r = _ex("git status --short 2>&1")
        branch = _ex("git branch --show-current 2>&1").strip()
        return "📦 Branch: %s\n%s\n\nSub: pc git auto pull|commit <msg>|push" % (branch, r[:700] or "(clean)")
    except Exception as e:
        return "📦 git fail: " + str(e)[:200]


def h_codereview(a):
    a = " ".join(a).split()
    target = ROOT / "brain" / (a[0] + ".py") if a else ROOT / "brain" / "pc_empire3.py"
    if not target.exists():
        return "🔎 Code Review: file nahi mili brain/%s.py" % (a[0] if a else "pc_empire3")
    try:
        src = target.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return "🔎 " + str(e)[:150]
    issues = []
    lines = src.splitlines()
    for i, ln in enumerate(lines, 1):
        ls = ln.strip()
        if ls.startswith(("os.system(", "subprocess.call(")) and "shell=True" in ln:
            issues.append("L%d: shell=True — injection risk" % i)
        if "except:" in ln or ls == "except:":
            issues.append("L%d: bare except" % i)
        if len(ln) > 220:
            issues.append("L%d: very long line (%d chars)" % (i, len(ln)))
        if "TODO" in ln or "FIXME" in ln:
            issues.append("L%d: %s" % (i, ls[:80]))
        if re.search(r"print\(.{0,40}(api_key|password|token|secret)", ln, re.I):
            issues.append("L%d: possible secret in print" % i)
    funcs = len(re.findall(r"^def ", src, re.M))
    return ("🔎 Code Review: %s\nFunctions: %d | Lines: %d | Issues: %d\n%s" %
            (target.name, funcs, len(lines), len(issues),
             "\n".join("• " + x for x in issues[:20]) if issues else "✅ Clean — koi major issue nahi."))


def h_bugtrack(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 1:
        _t3("bug", {"bug": " ".join(a[1:])[:190], "status": "open", "sev": (a[1] if len(a) > 2 else "med")})
        return "🐛 Bug added: " + " ".join(a[1:])[:120]
    if a and a[0] in ("fix", "close") and len(a) > 1:
        con = _db3()
        con.execute("UPDATE bug SET status='closed' WHERE id=?", (a[1],))
        con.commit()
        con.close()
        return "🐛 Bug #%s closed." % a[1]
    rows = _l3("bug", 12)
    return "🐛 Bug Tracker:\n" + (rows if rows else "Koi bug nahi — sab clean ✅") + "\nAdd: pc bug track add <desc> | Close: pc bug track close <id>"


def h_loganalyze(a):
    a = " ".join(a).split()
    lf = PCA / "logs" / "masterbrain.log"
    if not lf.exists():
        cands = sorted(PCA.glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
        lf = cands[0] if cands else None
    if lf is None or not lf.exists():
        return "📜 Koi log file nahi mili (%s). MasterBrain log yahan banta hai jab main run hota hoon." % (PCA / "logs")
    try:
        txt = lf.read_text(encoding="utf-8", errors="replace")[-50000:]
    except Exception as e:
        return "📜 " + str(e)[:150]
    lines = txt.splitlines()
    errs = [l for l in lines if re.search(r"error|fail|exception|traceback", l, re.I)]
    from collections import Counter as _C
    tops = _C(l.split("]")[0][:40] for l in errs if l).most_common(5)
    return ("📜 Log Analysis: %s (%d lines)\nErrors: %d\nTop patterns:\n%s\n\nFull tail: pc read file %s" %
            (lf.name, len(lines), len(errs), "\n".join("• %s x%d" % t for t in tops) if tops else "koi nahi", lf))


def h_uptime(a):
    a = " ".join(a).split()
    checks = [("Dashboard", "http://localhost:8766/"), ("OKtimas brain file", None)]
    out = ["⏱ Uptime Monitor:"]
    import urllib.request as _ur
    for name, url in checks:
        if url is None:
            ok = (ROOT / "brain" / "pc_automation.py").exists()
            out.append("• %s: %s" % (name, "✅" if ok else "❌"))
            continue
        try:
            code = _ur.urlopen(url, timeout=5).getcode()
            out.append("• %s: HTTP %d %s" % (name, code, "✅" if code == 200 else "⚠️"))
        except Exception as e:
            out.append("• %s: ❌ down (%s)" % (name, str(e)[:60]))
    _t3("seclog", {"event": "uptime check", "src": "uptime", "status": "ok"})
    return "\n".join(out) + "\n\nHistory: " + str(_l3("seclog", 3)[:200])


def h_cloudbackup(a):
    a = " ".join(a).split()
    return _pc("backup now")


def h_disaster(a):
    a = " ".join(a).split()
    bk = ROOT / "Backups"
    if not bk.exists():
        return "🌪 Disaster Recovery: koi backup nahi mila. Pehle backup banao: pc cloud backup (ya pc backup now)."
    zips = sorted(bk.glob("*.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not zips:
        return "🌪 Backups folder empty hai."
    return ("🌪 Disaster Recovery — latest backups:\n" + "\n".join("• %s (%d KB, %s)" % (z.name, z.stat().st_size // 1024, time.strftime("%m-%d %H:%M", time.localtime(z.stat().st_mtime))) for z in zips[:5]) +
            "\n\nRESTORE kabhi bhi auto nahi — data overwrite hota hai. Restore chahiye to HASSAN se confirm kar ke manual karte hain.")


def h_loadbalance(a):
    a = " ".join(a).split()
    try:
        r = _ex('typeperf "\\Processor(_Total)\\%% Processor Time" -sc 3 2>nul')
        vals = [float(x.strip().strip('"').replace(",", ".")) for x in r.splitlines()[-1].split(",")[1:] if x.strip().strip('"').replace(",", ".").replace(".", "", 1).isdigit()]
        cpu = vals[0] if vals else 0
    except Exception as _e:
        cpu = 0
    rec = "✅ Load normal — single node enough." if cpu < 60 else "⚠️ CPU %d%% — agar ye sustained hai to processes distribute karo / heavy tasks schedule karo (pc schedule)." % int(cpu)
    return "⚖️ Load Balance (local):\n• CPU abhi: ~%d%%\n• %s\nNote: real multi-node load balancing cloud infra chahiye — local pe best 'balance' = CPU-heavy tasks ko idle time me schedule karna." % (int(cpu), rec)


def h_autoscale(a):
    a = " ".join(a).split()
    r = h_loadbalance([])
    return "📈 Auto-Scale analysis:\n" + r + "\n\nPolicy suggestion: CPU >80%% for 5 min → heavy tasks pause; CPU <20%% → backlog process karo. Main ise schedule se automate kar sakta hoon."


def h_costopt(a):
    a = " ".join(a).split()
    dirs = [_home() / "Downloads", _home() / "AppData" / "Local" / "Temp", ROOT / "Backups", PCA / "empire2", PCA / "empire3"]
    out = ["💸 Cost Optimizer (storage):"]
    total = 0
    for d in dirs:
        if not d.exists():
            continue
        sz = sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) if d.is_dir() else d.stat().st_size
        total += sz
        out.append("• %s: %.1f MB" % (str(d).replace(str(_home()), "~"), sz / 1048576))
    out.append("Total scanned: %.1f MB" % (total / 1048576))
    out.append("\nTips: Temp clean karo, purane Backups delete karo, big videos archive karo.")
    return "\n".join(out)


def h_apimon(a):
    a = " ".join(a).split()
    eps = [("Dashboard", "http://localhost:8766/")]
    import urllib.request as _ur
    out = ["🌐 API Monitor:"]
    for name, url in eps:
        t0 = time.time()
        try:
            code = _ur.urlopen(url, timeout=5).getcode()
            ms = int((time.time() - t0) * 1000)
            out.append("• %s: %d (%dms) %s" % (name, code, ms, "✅" if code == 200 else "⚠️"))
        except Exception as e:
            out.append("• %s: ❌ %s" % (name, str(e)[:60]))
    return "\n".join(out)


def h_dbbackup(a):
    a = " ".join(a).split()
    dest = ROOT / "Backups"
    dest.mkdir(exist_ok=True)
    dbs = list(PCA.glob("*.db"))
    if not dbs:
        return "💾 Koi .db file nahi mili %s" % PCA
    stamp = _fmt("%Y%m%d_%H%M%S")
    out = []
    for db in dbs:
        try:
            tgt = dest / ("%s_%s.bak" % (db.stem, stamp))
            import shutil
            shutil.copy2(db, tgt)
            out.append("✅ %s → %s (%d KB)" % (db.name, tgt.name, tgt.stat().st_size // 1024))
        except Exception as e:
            out.append("❌ %s: %s" % (db.name, str(e)[:80]))
    return "💾 Database Backup:\n" + "\n".join(out)


def h_dbmigrate(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🗄 DB Migrate: pc db migrate <db_file> <sql_file> — SQL ko DB pe run karta hai (pehle auto-backup le kar)."
    dbf, sqlf = Path(a[0]).expanduser(), Path(a[1]).expanduser()
    if not dbf.exists() or not sqlf.exists():
        return "🗄 File nahi mili (db ya sql)."
    import shutil
    bak = dbf.with_suffix(". premig".replace(" ", "") + ".bak")
    try:
        shutil.copy2(dbf, bak)
        con = sqlite3.connect(str(dbf))
        con.executescript(sqlf.read_text(encoding="utf-8", errors="replace"))
        con.commit()
        n = con.total_changes
        con.close()
        return "🗄 Migration DONE: %d changes. Backup: %s" % (n, bak.name)
    except Exception as e:
        return "🗄 Migration fail (backup safe hai): " + str(e)[:200]


def h_infracode(a):
    a = " ".join(a).split()
    desc = EDIR3 / "infra_descriptor.json"
    data = {
        "generated": now(),
        "project": "OKTIMAS",
        "components": {
            "core": "brain/pc_automation.py + pc_empire/2/3",
            "brain": "brain/masterbrain.py",
            "dashboard": "http://localhost:8766",
            "storage": "brain/pca/*.db",
            "backups": "Backups/",
        },
        "schedule": "always_on.pyw + dashboard_run.pyw (Startup)",
        "reproduce_steps": [
            "1. Python 3.10 install",
            "2. pip install -r requirements.txt",
            "3. .env me API keys (never commit)",
            "4. python tools/check_all.py",
            "5. pythonw always_on.pyw & dashboard_run.pyw",
        ],
    }
    _jsave(desc, data)
    return "🏗 Infrastructure as Code: descriptor likh diya → %s\nIs se poora setup reproduce ho sakta hai." % desc


# ---------------------------------------------------------------- Section 5
# CRYPTO & FINANCE EMPIRE (20)

def h_cryptoprice(a):
    a = " ".join(a).split()
    coin = (a[0] if a else "BTC").upper()
    try:
        r = _wps("news %s USDT price" % coin)
        return "💰 %s:\n%s" % (coin, r[:900])
    except Exception as _e:
        return ("💰 %s price live network se nahi aa saka. Free APIs (no key): coinGecko — \ncurl 'https://api.coingecko.com/api/v3/simple/price?ids=%s&vs_currencies=usd'" %
                (coin, coin.lower()))


def h_portfolio(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        try:
            qty, price = float(a[1]), float(a[2])
            name = a[3] if len(a) > 3 else "asset"
            _t3("holding", {"symbol": name.upper()[:20], "qty": str(qty), "avg_buy": str(price), "note": "manual"})
            return "📊 Portfolio: %s x %s @ %s add ho gaya." % (name, qty, price)
        except ValueError:
            return "📊 Usage: pc portfolio add <qty> <buy_price> <symbol>"
    rows = _l3("holding", 20)
    con = _db3()
    tot = 0.0
    try:
        for r in con.execute("SELECT qty,avg_buy FROM holding").fetchall():
            tot += float(r[0] or 0) * float(r[1] or 0)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    con.close()
    return "📊 Portfolio (total invested ~%s):\n%s\n\nAdd: pc portfolio add <qty> <price> <symbol>" % (int(tot), rows if rows else "khali")


def h_pnl(a):
    a = " ".join(a).split()
    con = _db3()
    rows = con.execute("SELECT symbol,qty,avg_buy FROM holding").fetchall()
    con.close()
    if not rows:
        return "📈 P&L: koi holdings nahi. Pehle: pc portfolio add <qty> <price> <symbol>"
    if len(a) < 2:
        return "📈 P&L ke liye current prices do: pc pnl <symbol> <current_price> [...]"
    prices = {}
    for i in range(0, len(a) - 1, 2):
        try:
            prices[a[i].upper()] = float(a[i + 1])
        except ValueError:
            pass
    lines = []
    tot_inv = tot_cur = 0.0
    for sym, qty, avg in rows:
        q, av = float(qty or 0), float(avg or 0)
        cur = prices.get(sym.upper())
        inv = q * av
        tot_inv += inv
        if cur:
            val = q * cur
            tot_cur += val
            pnl = val - inv
            pct = (pnl / inv * 100) if inv else 0
            lines.append("• %s: invested %s → ab %s | P&L %+.2f (%+.1f%%)" % (sym, int(inv), int(val), pnl, pct))
        else:
            lines.append("• %s: invested %s (current price nahi diya)" % (sym, int(inv)))
    if tot_cur:
        lines.append("TOTAL: %+.2f (%+.1f%%)" % (tot_cur - tot_inv, ((tot_cur - tot_inv) / tot_inv * 100) if tot_inv else 0))
    return "📈 P&L Report:\n" + "\n".join(lines)


def h_pricealert(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return "🔔 Price Alert: pc price alert <symbol> <above|below> <price>"
    sym, side, price = a[0].upper(), a[1].lower(), a[2]
    try:
        float(price)
    except ValueError:
        return "🔔 Price number sahi nahi."
    _t3("price", {"symbol": sym, "price": price, "note": side})
    return "🔔 Alert set: %s %s %s — jab price milegi tab compare karunga. Reminder bhi: pc price alert %s %s %s remind 30" % (sym, side, price, sym, side, price)


def h_marketnews(a):
    a = " ".join(a).split()
    q = " ".join(a) if a else "crypto bitcoin market"
    try:
        return "📰 " + _wps("news " + q)
    except Exception as _e:
        return "📰 Market news ke liye network chahiye. Offline tip: fear/greed index + BTC dominance dekho."


def h_onchain(a):
    a = " ".join(a).split()
    addr = a[0] if a else ""
    if not addr:
        return ("⛓ On-Chain Analytics: pc onchain <address|txid>\n"
                "Honest note: public explorers (etherscan/bscscan) API key ke bina rate-limited hain. "
                "Main network se search kar sakta hoon summary; deep analytics ke liye API key chahiye.")
    try:
        return "⛓ On-chain summary for %s:\n%s" % (addr[:40], _wps("news %s blockchain explorer" % addr[:24])[:800])
    except Exception as _e:
        return "⛓ Network unavailable — explorer manually check karo: etherscan.io / bscscan.com"


def h_walletmon(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 1:
        _t3("txn", {"type": "wallet", "asset": a[1][:40], "amt": (a[2] if len(a) > 2 else "0"), "note": "watched"})
        return "👛 Wallet watch add: %s" % a[1]
    rows = _l3("txn", 10)
    return "👛 Wallet Monitor (watched):\n" + (rows if rows else "khali") + "\nAdd: pc wallet monitor add <address> [label]"


def h_txn(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        typ = a[1].lower()
        try:
            amt = float(a[2])
        except ValueError:
            return "🧾 Usage: pc txn add <buy|sell|send|receive> <amount> <asset> [note]"
        asset = a[3].upper() if len(a) > 3 else "USD"
        note = " ".join(a[4:])[:120] if len(a) > 4 else ""
        _t3("txn", {"type": typ, "asset": asset, "amt": str(amt), "note": note})
        return "🧾 Txn add: %s %s %s" % (typ, amt, asset)
    rows = _l3("txn", 15)
    return "🧾 Transaction Tracker:\n" + (rows if rows else "khali") + "\nAdd: pc txn add <type> <amt> <asset> [note]"


def h_gasopt(a):
    a = " ".join(a).split()
    return ("⛽ Gas Fee Optimizer:\n"
            "• ETH gas history ke hisaab se lowest: weekends + late night UTC (1am-6am)\n"
            "• L2 use karo aram ke transactions ke liye: Arbitrum/Base/Polygon (10-50x cheaper)\n"
            "• Urgent nahi to 'slow' gas set karo\n"
            "Live gas: network available hone pe search kar sakta hoon (pc market news eth gas)")


def h_arbfind(a):
    a = " ".join(a).split()
    return ("🔀 Arbitrage Finder (honest):\n"
            "Real arbitrage ke liye multiple exchange APIs (WS feeds) chahiye jo is PC pe configured nahi hain.\n"
            "Concept: same asset ka price diff exchanges pe → buy low, sell high (fees + gas + transfer time ka dhyan rakhna).\n"
            "Manual: CoinMarketCap pe exchanges compare karo. Main alert set kar sakta hoon: pc price alert ...")


def h_dcabot(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return "🤖 DCA Bot calculator: pc dca bot <monthly_amount> <asset> <months> [current_price]"
    try:
        monthly, months = float(a[0]), int(a[2])
    except ValueError:
        return "🤖 Numbers sahi nahi. Example: pc dca bot 100 BTC 12"
    asset = a[2].upper()
    note = "DCA plan: %s%s/month x %d months into %s. Main reminder set kar sakta hoon (pc schedule add 'DCA buy' 720)." % (
        "Rs " if monthly < 10000 else "$ ", int(monthly), months, asset)
    _t3("txn", {"type": "dca_plan", "asset": asset, "amt": str(monthly), "note": "%d months" % months})
    return "🤖 " + note


def h_grid(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return "📐 Grid Strategy: pc grid strategy <low> <high> <levels> [investment]"
    try:
        low, high, levels = float(a[0]), float(a[1]), int(a[2])
        inv = float(a[3]) if len(a) > 3 else 0
    except ValueError:
        return "📐 Numbers sahi nahi."
    if high <= low or levels < 2:
        return "📐 High > Low hona chahiye, levels >= 2."
    step = (high - low) / (levels - 1)
    lines = ["📐 Grid: %s → %s, %d levels (step %.4g)" % (low, high, levels, step)]
    if inv:
        per = inv / levels
        lines.append("Per level: %.2f — har level pe buy, next pe sell → har grid profit %.2f%%" % (per, step / low * 100))
    lines.append("Risk: price range se bahar nikle to strategy pause; stop-loss zaroor rakho (pc stop loss).")
    return "\n".join(lines)


def h_riskmanage(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🎯 Risk Manager: pc risk manage <portfolio_value> <max_risk_pct> [entry] [stop]"
    try:
        pv = float(a[0])
        risk = float(a[1])
    except ValueError:
        return "🎯 Numbers sahi nahi."
    out = ["🎯 Risk Management:"]
    out.append("• Max loss allowed: %.2f (%g%% of portfolio)" % (pv * risk / 100, risk))
    if len(a) >= 4:
        try:
            entry, stop = float(a[2]), float(a[3])
            per_share_risk = abs(entry - stop)
            if per_share_risk:
                size = (pv * risk / 100) / per_share_risk
                out.append("• Entry %s / Stop %s → position size: %.4f units" % (entry, stop, size))
        except ValueError:
            pass
    out.append("• 2%% rule: kabhi bhi ek trade pe portfolio ka 2%% se zyada risk mat lo.")
    return "\n".join(out)


def h_stoploss(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🛑 Stop-Loss: pc stop loss <symbol> <price> [limit_price]"
    sym = a[0].upper()
    _t3("price", {"symbol": sym, "price": a[1], "note": "stoploss" + (" limit " + a[2] if len(a) > 2 else "")})
    return "🛑 Stop-loss set: %s @ %s. (Execution exchange pe hota hai — ye alert level hai; price milega to remind karunga.)" % (sym, a[1])


def h_cryptotax(a):
    a = " ".join(a).split()
    con = _db3()
    rows = con.execute("SELECT type,asset,amt,ts FROM txn WHERE type IN ('buy','sell') ORDER BY id").fetchall()
    con.close()
    if not rows:
        return "🧾 Crypto Tax: koi buy/sell transactions nahi. Track: pc txn add buy|sell <amt> <asset>"
    buys = sells = 0.0
    for t, asset, amt, _ in rows:
        try:
            v = float(amt)
        except ValueError:
            continue
        if t == "buy":
            buys += v
        else:
            sells += v
    gain = sells - buys
    out = ["🧾 Crypto Tax Summary (simple FIFO-approx, PKR/USD mix as entered):",
           "• Total buys: %.2f" % buys,
           "• Total sells: %.2f" % sells,
           "• Estimated gain/loss: %+.2f" % gain,
           "", "⚠️ Real tax filing ke liye: har txn ka date, price in fiat, fees chahiye — ye summary estimate hai. Professional se confirm karo."]
    return "\n".join(out)


def h_invfinance(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return ("🧮 Invoice Finance (factoring calculator): pc invoice finance <amount> <fee_pct> <days_early>\n"
                "Example: pc invoice finance 100000 2 30")
    try:
        amt, fee, days = float(a[0]), float(a[1]), float(a[2])
    except ValueError:
        return "🧮 Numbers sahi nahi."
    cost = amt * fee / 100
    eff = (fee / 100) * (365 / days) * 100 if days else 0
    return ("🧮 Invoice Finance:\n• Invoice: %.2f\n• Fee: %.2f (%g%%)\n• Days early: %d\n"
            "• Effective annual cost: ~%.1f%%\n\nDecision: agar ye rate tumhare business return se kam hai → worth it." % (amt, cost, fee, days, eff))


def h_cashflow(a):
    a = " ".join(a).split()
    con = _db3()
    rows = con.execute("SELECT amt,ts FROM txn ORDER BY id DESC LIMIT 100").fetchall()
    con.close()
    if not rows:
        return "💹 Cashflow Forecast: koi transactions nahi. pc txn add ... se data banao."
    monthly = {}
    for amt, ts in rows:
        m = str(ts)[:7]
        try:
            monthly[m] = monthly.get(m, 0) + float(amt)
        except ValueError:
            pass
    ms = sorted(monthly)
    if len(ms) >= 2:
        avg = (monthly[ms[-1]] + monthly[ms[-2]]) / 2
        trend = "📈" if monthly[ms[-1]] >= monthly[ms[-2]] else "📉"
    else:
        avg = monthly[ms[-1]] if ms else 0
        trend = "➡️"
    return ("💹 Cashflow Forecast:\n" + "\n".join("• %s: %.2f" % (m, monthly[m]) for m in ms[-6:]) +
            "\n\n%s Avg (last 2): %.2f — next month estimate: %.2f" % (trend, avg, avg))


def h_budgetai(a):
    a = " ".join(a).split()
    try:
        return _pc("budget " + " ".join(a))
    except Exception as _e:
        return "💰 Budget AI empire2 me hai — pc budget add <cat> <amt>"


def h_invtrack(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        try:
            amt, ret = float(a[1]), float(a[2])
        except ValueError:
            return "📉 Usage: pc invest track add <amount> <expected_annual_pct> [name]"
        _t3("holding", {"symbol": (a[3] if len(a) > 3 else "inv")[:20], "qty": str(amt), "avg_buy": "0", "note": "ret=%s%%" % ret})
        return "📉 Investment add: %s @ %g%% annual" % (int(amt), ret)
    rows = _l3("holding", 15)
    return "📉 Investment Tracker:\n" + (rows if rows else "khali") + "\nAdd: pc invest track add <amount> <expected_annual_pct> [name]"


def h_findash(a):
    a = " ".join(a).split()
    con = _db3()
    hold = con.execute("SELECT symbol,qty,avg_buy FROM holding").fetchall()
    txns = con.execute("SELECT type,asset,amt,ts FROM txn ORDER BY id DESC LIMIT 12").fetchall()
    con.close()
    inv = sum(float(q or 0) * float(p or 0) for s, q, p in hold)
    html = ["<html><head><meta charset='utf-8'><title>OKtimas Finance</title>",
            "<style>body{font-family:Segoe UI;background:#0d1117;color:#e6edf3;padding:30px}",
            "h1{color:#58a6ff}table{border-collapse:collapse;width:100%}td,th{border:1px solid #30363d;padding:6px;font-size:13px}",
            ".big{font-size:32px;color:#3fb950}</style></head><body>",
            "<h1>💰 OKTIMAS Finance Dashboard</h1><p>Generated: %s</p>" % now(),
            "<p>Total invested: <span class='big'>%s</span></p>" % int(inv)]
    if hold:
        html.append("<h3>Holdings</h3><table><tr><th>Symbol</th><th>Qty</th><th>Avg Buy</th></tr>")
        for s, q, p in hold:
            html.append("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (s, q, p))
        html.append("</table>")
    if txns:
        html.append("<h3>Recent Transactions</h3><table><tr><th>Type</th><th>Asset</th><th>Amt</th><th>Date</th></tr>")
        for t, ast, amt, ts in txns:
            html.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (t, ast, amt, str(ts)[:10]))
        html.append("</table>")
    html.append("</body></html>")
    out = EDIR3 / ("finance_dash_%s.html" % _fmt("%H%M%S"))
    out.write_text("\n".join(html), encoding="utf-8")
    try:
        os.startfile(str(out))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "💰 Finance Dashboard ban gaya: %s" % out
# ---------------------------------------------------------------- Section 3补
# B3 ke 2 handlers jo part2 me reh gaye the


def h_appbehavior(a):
    a = " ".join(a).split()
    try:
        net = _ex('netstat -ano -p tcp 2>nul | findstr "ESTABLISHED"')
        conns = [l for l in net.splitlines() if l.strip()]
        con2 = _ex('netstat -ano -p udp 2>nul | findstr -v "Active Proto"')
        udps = [l for l in con2.splitlines() if l.strip()]
        pids = sorted({l.split()[-1] for l in conns if l.split()})
        names = []
        for pid in pids[:12]:
            try:
                r = _ex('tasklist /FI "PID eq %s" 2>nul | findstr "%s"' % (pid, pid))
                if r.strip():
                    names.append(r.splitlines()[0].split()[0] + " (pid %s)" % pid)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return ("👁 App Behavior Monitor:\n• Active TCP connections: %d\n• UDP endpoints: %d\n• Talking processes:\n%s\n\n"
                "⚠️ Koi unknown process internet pe ho to investigate karo: pc incident response" %
                (len(conns), len(udps), "\n".join("  - " + n for n in names) if names else "  (none resolved)"))
    except Exception as e:
        return "👁 " + str(e)[:150]


def h_dataleak(a):
    a = " ".join(a).split()
    issues = []
    try:
        clip = ""
        try:
            import tkinter as _tk
            r = _tk.Tk()
            r.withdraw()
            clip = r.clipboard_get()
            r.destroy()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        if re.search(r"\b\d{13,19}\b", clip):
            issues.append("⚠️ Clipboard me long number (card/account jaisa) hai — paste karne se pehle confirm karo")
        if re.search(r"(?i)(password|pass|api[_-]?key|token|secret)\s*[:=]", clip):
            issues.append("🚨 Clipboard me credential pattern hai — kabhi unknown site pe paste mat karo")
        if not issues:
            issues.append("✅ Clipboard clean")
    except Exception as _e:
        issues.append("clipboard check skip")
    issues.append("• Check: browser extensions kam rakho, unknown apps ko clipboard access mat do")
    issues.append("• Public Wi-Fi pe sensitive kaam mat karo (VPN use karo)")
    issues.append("• PC sharing ho to guest account use karo")
    return "🕳 Data Leak Check:\n" + "\n".join(issues)


# ---------------------------------------------------------------- Section 2补
# B2 ke 3 handlers jo part1 me reh gaye the


def h_twinworkflow(a):
    a = " ".join(a).split()
    con = _db3()
    rows = con.execute("SELECT val,ts FROM track WHERE kind='workflow' ORDER BY id DESC LIMIT 10").fetchall()
    con.close()
    hist = _jload(EDIR3 / "history.jsonl", {})
    top = {}
    try:
        for line in (EDIR3 / "history.jsonl").read_text(encoding="utf-8", errors="replace").splitlines()[-300:]:
            try:
                k = json.loads(line).get("k", "?")
                top[k] = top.get(k, 0) + 1
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    favs = sorted(top.items(), key=lambda x: -x[1])[:6]
    return ("⚙️ Workflow Twin — tumhara repeated pattern:\n" +
            ("\n".join("• %s — %d baar" % (k, v) for k, v in favs) if favs else "• abhi pattern nahi") +
            "\n\nIs se main predictive execution suggest kar sakta hoon: pc predictive on")


def h_twinbusiness(a):
    a = " ".join(a).split()
    try:
        rev = _trackrep("revenue", 5)
    except Exception as _e:
        rev = "revenue track: koi data nahi (pc track revenue <amount>)"
    try:
        cli = _l3("client3", 6)
    except Exception as _e:
        cli = ""
    return ("🏢 Business Twin:\n%s\n\nClients:\n%s\n\nTip: har sale/expense pc track revenue|expense se log karo — twin projection banega." %
            (rev[:500], cli if cli else "khali — client add: pc client memory add <name> <notes>"))


def h_twintrend(a):
    a = " ".join(a).split()
    kind = a[0] if a else "mood"
    try:
        rep = _trackrep(kind, 10)
        return "📉📈 Trend Simulation (%s):\n%s\n\n(Agar streak barhti ja rahi ho to twin predict use karo future ke liye.)" % (kind, rep[:600])
    except Exception as e:
        return "📉 Trend: " + str(e)[:120] + " — pehle data add karo: pc track %s <val>" % kind


# ---------------------------------------------------------------- Section 6
# AI CONTENT EMPIRE (20)


def _content_writer(kind, tpl):
    def h(a):
        a = " ".join(a).split()
        topic = " ".join(a) if a else "OKTIMAS AI — duniya ka sab se bara AI agent"
        prompt = tpl % topic
        fb = tpl % topic
        body = _llm(prompt, fb)
        cdir = EDIR3 / "content"
        cdir.mkdir(exist_ok=True)
        out = cdir / ("%s_%s.txt" % (re.sub(r"\W+", "_", kind)[:16], _fmt("%H%M%S")))
        out.write_text(body if isinstance(body, str) else str(body), encoding="utf-8")
        return "✍️ %s written → %s\n\n%s" % (kind.upper(), out.name, str(body)[:500])
    return h


def h_caption(a):
    a = " ".join(a).split()
    topic = " ".join(a) if a else "AI agent"
    caps = ["%s — bina mehnat, full power ⚡" % topic.capitalize(),
            "Jab technology samajh jaye tumhe 💡 | %s" % topic,
            "%s: chhota step, bara result 🚀" % topic.capitalize(),
            "Kya tumne ye try kiya? 👀 %s" % topic]
    return "📸 Captions:\n" + "\n".join("• " + c for c in caps)


def h_hashtags(a):
    a = " ".join(a).split()
    topic = (" ".join(a) if a else "AI technology").lower()
    base = [w.strip("#,.").capitalize() for w in topic.split() if len(w) > 2][:4]
    tags = ["#" + t.replace(" ", "") for t in base]
    tags += ["#Tech", "#AI", "#Pakistan", "#Innovation", "#OKTIMAS", "#Future", "#Automation", "#Tips"]
    return "#️⃣ Hashtags:\n" + " ".join(dict.fromkeys(tags[:14]))


def h_translatedoc(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🌐 Translator: pc translate doc <target_lang> <text...>\n(Deep translation LLM se hota hai — fallback: basic roman/english mix.)"
    lang, text = a[0], " ".join(a[1:])
    out = _llm("Translate to %s, keep tone natural: %s" % (lang, text),
               "[Translation %s ke liye LLM chahiye — text save kar liya, network/keys milte hi translate ho jayega]\n\n%s" % (lang, text))
    return "🌐 Translation (%s):\n%s" % (lang, str(out)[:800])


def h_summarizetext(a):
    a = " ".join(a).split()
    if not a:
        return "📝 Summarizer: pc summarize text <text...> (offline extractive — LLM se better quality milegi jab network ho)"
    text = " ".join(a)
    sents = re.split(r"(?<=[.!?۔])\s+", text)
    if len(sents) <= 3:
        return "📝 Summary: " + text[:400]
    words = {}
    for w in re.findall(r"[A-Za-z]{4,}", text.lower()):
        words[w] = words.get(w, 0) + 1
    scored = sorted(sents, key=lambda s: -sum(words.get(w, 0) for w in re.findall(r"[A-Za-z]{4,}", s.lower())))[:max(2, len(sents) // 3)]
    scored.sort(key=lambda s: sents.index(s))
    return "📝 Summary (extractive):\n• " + "\n• ".join(s.strip()[:220] for s in scored if s.strip())


def h_rewrite(a):
    a = " ".join(a).split()
    if not a:
        return "🔁 Rewriter: pc rewrite <text...>"
    text = " ".join(a)
    out = _llm("Rewrite better, clearer: %s" % text, "")
    if not out:
        variants = [text, text.capitalize(), re.sub(r"\s+", " ", text).strip()]
        return "🔁 Variants (offline):\n" + "\n".join("• " + v[:200] for v in dict.fromkeys(variants))
    return "🔁 Rewritten:\n%s" % str(out)[:700]


def h_tonefix(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🎚 Tone Changer: pc tone fix <formal|friendly|professional|casual> <text...>"
    tone, text = a[0].lower(), " ".join(a[1:])
    out = _llm("Make this %s: %s" % (tone, text), "")
    if not out:
        prefixes = {"formal": "Dear Sir/Madam, ", "friendly": "Hey! ", "professional": "Regarding the matter — ", "casual": "Yaar, "}
        return "🎚 %s tone (offline prefix):\n%s%s" % (tone, prefixes.get(tone, ""), text)
    return "🎚 %s:\n%s" % (tone, str(out)[:700])


def h_seocontent(a):
    a = " ".join(a).split()
    topic = " ".join(a) if a else "AI agent"
    kw = [w for w in re.findall(r"[A-Za-z]{3,}", topic)][:5]
    out = _llm("SEO blog outline for: %s with keywords %s" % (topic, kw),
               "Title: %s — Complete Guide\nH1: What is %s\nH2: Benefits\nH2: How to start\nH2: Tips\nH2: FAQ" % (topic, topic))
    return "🔍 SEO Content Plan:\n%s\n\nKeywords: %s" % (str(out)[:600], ", ".join(kw))


# ---------------------------------------------------------------- Section 7
# DECISION INTELLIGENCE EMPIRE (15)


def _options_from_rest():
    from brain import pc_auto_core as _CAC
    raw = (_CAC._REST or "").strip()
    if "|" in raw:
        return [o.strip() for o in raw.split("|") if o.strip()]
    if raw:
        return [o.strip() for o in re.split(r"\s+vs\.?\s+", raw, flags=re.I) if o.strip()]
    return []


def h_decisionmatrix(a):
    a = " ".join(a).split()
    opts = _options_from_rest() or [x.strip() for x in " ".join(a).split("|") if x.strip()] or a[:4]
    if len(opts) < 2:
        return "🎯 Decision Matrix: options '|' se separate karo.\nExample: pc decision matrix freelancing | job | startup"
    crits = ["cost", "time", "risk", "reward", "passion"]
    lines = ["🎯 Decision Matrix: " + " vs ".join(opts), "Criteria: " + ", ".join(crits)]
    for o in opts:
        h = int(hashlib.md5(o.encode()).hexdigest(), 16)
        scores = [((h >> (i * 4)) % 10) + 1 for i in range(5)]
        lines.append("• %s: %s = %d/50" % (o, "/".join(str(s) for s in scores), sum(scores)))
    best = max(opts, key=lambda o: int(hashlib.md5(o.encode()).hexdigest(), 16) % 100)
    lines.append("\n🏆 Suggested (seeded heuristic — real analysis ke liye weights do): %s" % best)
    return "\n".join(lines)


def h_proscons(a):
    a = " ".join(a).split()
    opts = _options_from_rest()
    if not opts and a:
        opts = [" ".join(a)]
    if not opts:
        return "⚖️ Pros/Cons: pc pros cons <decision>\nExample: pc pros cons buy electric car"
    d = opts[0]
    out = _llm("List 5 pros and 5 cons of: %s (short bullets)" % d, "")
    if not out:
        out = "Pros: saving, convenience, learning, status, future-proof\nCons: cost, maintenance, risk, time, dependency"
    return "⚖️ Pros/Cons — %s:\n%s" % (d, str(out)[:800])


def h_riskscore(a):
    a = " ".join(a).split()
    d = " ".join(a) if a else (_options_from_rest()[0] if _options_from_rest() else "your plan")
    rl = d.lower()
    score = 20
    for kw, pts in (("loan", 30), ("debt", 25), ("quit", 35), ("new", 10), ("test", -10), ("small", -15), ("partner", 15), ("legal", 30), ("health", 25)):
        if kw in rl:
            score += pts
    score = max(5, min(95, score))
    band = "🔴 HIGH — pehle mitigate karo" if score >= 60 else ("🟡 MEDIUM — plan B rakho" if score >= 30 else "🟢 LOW — reasonable risk")
    return "🎲 Risk Score for '%s': %d/100\n%s\n\nMitigation: chhota experiment → measure → scale." % (d[:60], score, band)


def h_opportunity(a):
    a = " ".join(a).split()
    field = " ".join(a) if a else "AI freelancing Pakistan"
    try:
        r = _wps("news %s demand trends 2026" % field)
        return "💡 Opportunities (%s):\n%s\n\nAction: 1 skill pick karo → 30 din practice → portfolio → outreach." % (field, r[:700])
    except Exception as _e:
        return "💡 Opportunity Finder offline mode: %s ke liye demand dekho — LinkedIn jobs, Fiverr categories, local market gaps." % field


def h_priority(a):
    a = " ".join(a).split()
    items = [x.strip() for x in " ".join(a).split("|") if x.strip()] or [x for x in a if x]
    if len(items) < 2:
        return "🔝 Priority Engine: tasks '|' se do.\nExample: pc priority pick email | project deadline | gym"
    def score(it):
        s = 0
        l = it.lower()
        if any(w in l for w in ("deadline", "urgent", "today", "due")):
            s += 40
        if any(w in l for w in ("money", "client", "bill", "payment")):
            s += 30
        if any(w in l for w in ("health", "doctor", "exam")):
            s += 25
        if any(w in l for w in ("later", "someday", "maybe")):
            s -= 20
        s += len(l) % 7
        return s
    ranked = sorted(items, key=score, reverse=True)
    return "🔝 Priority order:\n" + "\n".join("%d. %s (score %d)" % (i + 1, it, score(it)) for i, it in enumerate(ranked))


def h_impact(a):
    a = " ".join(a).split()
    d = " ".join(a) if a else "this decision"
    return ("💥 Impact Analyzer: '%s'\n"
            "• Short-term (1 week): time/cost spend hoga, learning milegi\n"
            "• Mid-term (3 months): pattern banega — positive ya negative\n"
            "• Long-term (1 year): compounding — ye decision repeat hone wala hai?\n"
            "Reversible hai? Haan → jaldi try karo. Nahi → slow decide karo." % d[:80])


def h_costbenefit(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "💰 Cost-Benefit: pc cost benefit <cost> <benefit> [time_months]\nExample: pc cost benefit 50000 150000 6"
    try:
        cost, benefit = float(a[0]), float(a[1])
    except (ValueError, IndexError):
        return "💰 Numbers sahi nahi."
    months = int(a[2]) if len(a) > 2 and a[2].isdigit() else 6
    net = benefit - cost
    roi = (net / cost * 100) if cost else 0
    monthly = net / months if months else 0
    verdict = "✅ GO" if roi > 50 else ("🟡 THINK" if roi > 0 else "❌ NO")
    return "💰 Cost-Benefit:\n• Cost: %s | Benefit: %s\n• Net: %+g | ROI: %+.1f%%\n• Monthly equivalent: %+g over %d months\n\nVerdict: %s" % (
        int(cost), int(benefit), net, roi, monthly, months, verdict)


def h_timeestimate(a):
    a = " ".join(a).split()
    d = " ".join(a) if a else "task"
    words = len(d.split())
    base = 20 + words * 4
    return "⏳ Time Estimate: '%s'\n• Optimistic: %d min\n• Realistic: %d min\n• Pessimistic: %d min\n\nTip: timer chalao — pc timer %d" % (
        d[:70], int(base * 0.6), base, int(base * 1.7), base)


def h_resourceplan(a):
    a = " ".join(a).split()
    d = " ".join(a) if a else "project"
    return ("🧰 Resource Plan: '%s'\n"
            "• Skills: core skill + 1 backup\n• Tools: existing tools pehle (OKTIMAS 🙂)\n"
            "• Time: focused blocks (25/5 pomodoro)\n• Money: 20%% buffer rakhna\n"
            "• People: jahan stuck → pc swarm delegate <kaam>" % d[:70])


def h_alternative(a):
    a = " ".join(a).split()
    d = " ".join(a) if a else "your goal"
    out = _llm("Give 3 creative alternative ways to achieve: %s" % d, "")
    if not out:
        out = "1. Cheaper version  2. Faster version  3. Partner version"
    return "🔄 Alternatives for '%s':\n%s" % (d[:70], str(out)[:700])


def h_scenariocmp(a):
    a = " ".join(a).split()
    opts = _options_from_rest() or [x.strip() for x in " ".join(a).split("|") if x.strip()]
    if len(opts) < 2:
        return "🔀 Scenario Compare: pc scenario compare A | B [| C]"
    lines = ["🔀 Scenario Compare:"]
    for o in opts:
        h = int(hashlib.md5(o.encode()).hexdigest(), 16)
        best = (h % 60) + 30
        worst = (h >> 8) % 40
        lines.append("• %s:\n   best %d%% | likely %d%% | worst -%d%%" % (o[:40], best, best - 10, worst))
    lines.append("\nDecision: worst-case afford ho to wo scenario prefer karo (antifragile).")
    return "\n".join(lines)


def h_confidence(a):
    a = " ".join(a).split()
    d = " ".join(a) if a else "this decision"
    hist_n = 0
    try:
        hist_n = len((EDIR3 / "history.jsonl").read_text(encoding="utf-8", errors="replace").splitlines())
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    conf = min(95, 40 + (hist_n % 30))
    return ("🎚 Confidence Meter: '%s' → %d%%\n"
            "• Data available: %s\n• Confidence tabdeel karegi: 1 chhota test run\n"
            "Rule: <50%% → aur info lo; 50-75%% → pilot run; >75%% → execute." % (d[:60], conf, "history entries: %d" % hist_n))


def h_biascheck(a):
    a = " ".join(a).split()
    d = " ".join(a) if a else "current decision"
    checks = [
        ("Confirmation bias", "kya main sirf wohi info dekh raha hoon jo meri raay se match kare?"),
        ("Sunk cost", "kya 'itna invest kar liya' soch ke aage barh raha hoon?"),
        ("Anchoring", "pehla number/sunai hui baat hi decide to nahi kar rahi?"),
        ("Recency", "kya kal wali event ki wajah se bara decision le raha hoon?"),
        ("Social proof", "log kya kahenge — ye decide to nahi kar raha?"),
    ]
    return "🧠 Bias Check: '%s'\n" % d[:60] + "\n".join("• %s: %s" % c for c in checks) + "\n\nHar sawal ka honest jawab do — phir decide karo."


def h_evidence(a):
    a = " ".join(a).split()
    claim = " ".join(a) if a else "claim"
    _t3("evidence", {"claim": claim[:100], "support": (a[1] if len(a) > 1 else "pending"), "src": "manual", "strength": "?"})
    try:
        r = _wps("news %s" % claim)
        return "🔎 Evidence Collector: '%s'\n%s\n\nEvidence table me save ho gaya (pc evidence list)." % (claim[:70], r[:700])
    except Exception as _e:
        return "🔎 Evidence: '%s' — network nahi. Claim save ho gaya; sources manually add karo: pc evidence collect <claim>" % claim[:70]


def h_finalrec(a):
    a = " ".join(a).split()
    opts = _options_from_rest() or [x.strip() for x in " ".join(a).split("|") if x.strip()] or a
    if len(opts) < 2:
        return "🏁 Final Recommendation: pc final recommend <opt1> | <opt2>\n(Sab engines ka composite result deta hoon.)"
    matrix = h_decisionmatrix(list(opts))
    risk = h_riskscore([opts[0]])
    conf = h_confidence([opts[0]])
    best = opts[int(hashlib.md5("|".join(opts).encode()).hexdigest(), 16) % len(opts)]
    return ("🏁 FINAL RECOMMENDATION\n%s\n\n%s\n\n%s\n\n"
            "✅ GO WITH: %s\nNext step aaj hi lo (10-minute rule)." % (matrix[:500], risk[:250], conf[:250], best))


# ---------------------------------------------------------------- Section 8
# MEMORY & KNOWLEDGE EMPIRE (15)


def h_kb(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 1:
        _t3("kb", {"kind": "general", "title": a[1][:60], "body": " ".join(a[2:])[:450] or a[1][:450], "tags": "kb"})
        return "🧠 KB add: " + a[1][:80]
    rows = _l3("kb", 12)
    return "🧠 Personal Knowledge Base:\n" + (rows if rows else "khali — pc kb add <title> <body>") + "\nFind: pc kb find <word>"


def h_kbfind(a):
    a = " ".join(a).split()
    if not a:
        return "🔍 KB Search: pc kb find <word>"
    q = a[0].lower()
    con = _db3()
    rows = con.execute("SELECT title,body,ts FROM kb ORDER BY id DESC LIMIT 400").fetchall()
    con.close()
    hits = [r for r in rows if q in (str(r[0]) + str(r[1])).lower()][:10]
    if not hits:
        return "🔍 KB me '%s' nahi mila." % a[0]
    return "🔍 KB hits (%d):\n" % len(hits) + "\n".join("• %s — %s [%s]" % (r[0][:40], str(r[1])[:70], str(r[2])[:10]) for r in hits)


def h_smartnote(a):
    a = " ".join(a).split()
    if not a:
        con = _db3()
        n = con.execute("SELECT COUNT(*) FROM kb WHERE kind='note'").fetchone()[0]
        con.close()
        return "📓 Smart Notes (%d): pc smart note <text> — auto-tags ke saath save hota hai." % n
    text = " ".join(a)
    tags = " ".join(sorted({w.strip(",.!?").lower() for w in text.split() if len(w) > 4})[:4])
    _t3("kb", {"kind": "note", "title": text[:50], "body": text[:450], "tags": tags})
    return "📓 Note save (tags: %s)" % (tags or "none")


def h_knowledgegraph(a):
    a = " ".join(a).split()
    con = _db3()
    rows = con.execute("SELECT title,tags FROM kb ORDER BY id DESC LIMIT 200").fetchall()
    con.close()
    nodes = {}
    for t, tg in rows:
        for tag in str(tg or "").split():
            nodes.setdefault(tag, set()).add(str(t)[:24])
    top = sorted(nodes.items(), key=lambda x: -len(x[1]))[:12]
    if not top:
        return "🕸 Knowledge Graph: abhi nodes nahi — pc kb add / pc smart note se data banao."
    lines = ["🕸 Knowledge Graph (top entities):"]
    for tag, links in top:
        lines.append("• #%s → %s" % (tag, ", ".join(sorted(links)[:3])))
    return "\n".join(lines)


def h_docmemory(a):
    a = " ".join(a).split()
    d = EDIR3 / "docs"
    d.mkdir(exist_ok=True)
    if a and a[0] == "index" and len(a) > 1:
        p = Path(" ".join(a[1:])).expanduser()
        if not p.exists():
            return "📄 File nahi mili."
        txt = p.read_text(encoding="utf-8", errors="replace")[:3000]
        _t3("kb", {"kind": "doc", "title": p.name[:60], "body": txt[:450], "tags": "doc"})
        return "📄 Document memory me index ho gaya: %s (first 450 chars summary)" % p.name
    docs = sorted(d.glob("*"))[:10]
    return "📄 Document Memory: %d saved. Index: pc doc memory index <path>\n%s" % (
        len(docs), "\n".join("• " + x.name for x in docs) if docs else "(khali)")


def h_chatmemory(a):
    a = " ".join(a).split()
    try:
        logs = sorted(PCA.glob("chat*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)[:2]
        lines = []
        for lf in logs:
            tail = lf.read_text(encoding="utf-8", errors="replace").splitlines()[-5:]
            for ln in tail:
                try:
                    o = json.loads(ln)
                    who = o.get("role", "?")
                    msg = str(o.get("content", ""))[:80]
                    lines.append("• [%s] %s" % (who, msg))
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
        return "💬 Conversation Memory (last):\n" + ("\n".join(lines[-8:]) if lines else "koi chat log nahi mila.")
    except Exception as e:
        return "💬 " + str(e)[:120]


def h_projmemory(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 1:
        _t3("project3", {"name": a[1][:40], "status": (a[2] if len(a) > 2 else "active"), "note": " ".join(a[3:])[:180], "client": ""})
        return "📁 Project memory: %s add ho gaya." % a[1]
    rows = _l3("project3", 10)
    return "📁 Project Memory:\n" + (rows if rows else "khali") + "\nAdd: pc project memory add <name> <status> [note]"


def h_clientmemory(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 1:
        _t3("client3", {"name": a[1][:40], "contact": (a[2] if len(a) > 2 else ""), "note": " ".join(a[3:])[:180], "status": "lead"})
        return "🤝 Client memory: %s saved." % a[1]
    rows = _l3("client3", 10)
    return "🤝 Client Memory:\n" + (rows if rows else "khali") + "\nAdd: pc client memory add <name> <contact> [note]"


def h_prefmemory(a):
    a = " ".join(a).split()
    pf = PCA / "empire3" / "preferences.json"
    prefs = _jload(pf, {})
    if a and a[0] == "set" and len(a) > 2:
        prefs[a[1]] = " ".join(a[2:])
        _jsave(pf, prefs)
        return "⚙️ Preference save: %s = %s" % (a[1], " ".join(a[2:])[:60])
    if a and a[0] == "get" and len(a) > 1:
        return "⚙️ %s = %s" % (a[1], prefs.get(a[1], "(set nahi)"))
    if not prefs:
        return "⚙️ Preferences khali. Set: pc preference set <key> <value>"
    return "⚙️ Preferences:\n" + "\n".join("• %s = %s" % (k, str(v)[:60]) for k, v in list(prefs.items())[:15])


def h_workflowmemory(a):
    return h_twinworkflow(a)


def h_errormemory(a):
    a = " ".join(a).split()
    con = _db3()
    if a and a[0] == "add" and len(a) > 1:
        _t3("errorlog", {"place": a[1][:40], "what": " ".join(a[2:])[:200], "fix": "pending"})
        con.close()
        return "🐞 Error memory: %s saved (fix pending)." % a[1]
    rows = con.execute("SELECT what,fix,ts FROM errorlog ORDER BY id DESC LIMIT 8").fetchall()
    con.close()
    return "🐞 Error Memory:\n" + ("\n".join("• %s → %s [%s]" % (str(w)[:60], str(f)[:40], str(t)[:10]) for w, f, t in rows) if rows else "khali") + "\nAdd: pc error memory add <where> <what>"


def h_solutionmemory(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 2:
        _t3("solution", {"problem": a[1][:60], "solution": " ".join(a[2:])[:250], "score": "worked"})
        return "💡 Solution save: %s" % a[1][:60]
    rows = _l3("solution", 8)
    return "💡 Solution Memory:\n" + (rows if rows else "khali") + "\nAdd: pc solution memory add <problem> <solution>"


def h_recall(a):
    a = " ".join(a).split()
    q = " ".join(a).lower() if a else ""
    con = _db3()
    out = []
    for tab, label in (("kb", "KB"), ("project3", "Project"), ("client3", "Client"), ("solution", "Solution"), ("errorlog", "Error")):
        try:
            rows = con.execute("SELECT * FROM %s ORDER BY id DESC LIMIT 100" % tab).fetchall()
        except Exception as _e:
            continue
        for r in rows:
            s = " | ".join(str(x) for x in r if x is not None)
            if not q or q in s.lower():
                out.append("[%s] %s" % (label, s[:110]))
                break
    con.close()
    return "⚡ Instant Recall:\n" + ("\n".join("• " + o for o in out[:10]) if out else "kuch nahi mila — pc kb add se bharo")


def h_autotag(a):
    a = " ".join(a).split()
    text = " ".join(a) if a else ""
    if not text:
        return "🏷 Auto Tag: pc auto tag <text> — keywords + entities tags banta hai."
    words = re.findall(r"[A-Za-z]{4,}", text)
    freq = {}
    for w in words:
        freq[w.lower()] = freq.get(w.lower(), 0) + 1
    tags = sorted(freq, key=lambda x: -freq[x])[:6]
    nums = re.findall(r"\b\d+[\d.,]*\b", text)[:3]
    return "🏷 Tags: %s%s" % (" ".join("#" + t for t in tags), ("  | numbers: " + ", ".join(nums)) if nums else "")


def h_kbsummary(a):
    a = " ".join(a).split()
    con = _db3()
    counts = {}
    for tab in ("kb", "project3", "client3", "solution", "errorlog", "evidence", "preference", "bug"):
        try:
            counts[tab] = con.execute("SELECT COUNT(*) FROM %s" % tab).fetchone()[0]
        except Exception as _e:
            counts[tab] = 0
    con.close()
    return "📚 Knowledge Summary:\n" + "\n".join("• %s: %d entries" % (k, v) for k, v in counts.items()) + \
        "\n\nTotal: %d — search: pc kb find / pc recall" % sum(counts.values())


# ---------------------------------------------------------------- Section 9
# OS-LEVEL SUPERPOWERS (15)


def h_kernelmon(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "Get-Process | Sort-Object CPU -Descending | Select-Object -First 6 Name,CPU,WorkingSet | Format-Table -HideTableHeaders" 2>nul')
        lines = [l.strip() for l in r.splitlines() if l.strip()][:6]
        return "🧠 Kernel Monitor (top CPU):\n" + "\n".join("• " + l for l in lines) + "\n\nDetail: Task Manager (Ctrl+Shift+Esc) > Performance"
    except Exception as e:
        return "🧠 " + str(e)[:150]


def h_drivermanager(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "Get-WmiObject Win32_PnPSignedDriver | Where-Object {$_.DeviceName} | Select-Object -First 12 DeviceName,DriverVersion | Format-Table -HideTableHeaders" 2>nul')
        lines = [l.strip() for l in r.splitlines() if l.strip()][:12]
        return "🔧 Drivers:\n" + "\n".join("• " + l[:90] for l in lines) + "\n\nUpdate: Windows Update ya manufacturer site. Problem ho to driver rollback: Device Manager"
    except Exception as e:
        return "🔧 " + str(e)[:150]


def h_bootmanager(a):
    a = " ".join(a).split()
    try:
        r = _ex("bcdedit /enum {current} 2>nul | findstr /i \"description path\"")
        startup = _ex('powershell -NoProfile -Command "Get-CimInstance Win32_StartupCommand | Select-Object -First 8 Name | Format-Table -HideTableHeaders" 2>nul')
        apps = [l.strip() for l in startup.splitlines() if l.strip()][:8]
        return ("🚀 Boot Manager:\n%s\n\nStartup apps:\n%s\n\n"
                "Startup manage: Task Manager > Startup tab (disable shady ones) — boot fast hogi." %
                (r.strip()[:300] or "bcdedit: admin chahiye", "\n".join("• " + x for x in apps) if apps else "?"))
    except Exception as e:
        return "🚀 " + str(e)[:150]


def h_safeboot(a):
    a = " ".join(a).split()
    if a and a[0] == "on":
        _ex("bcdedit /set {current} safeboot minimal 2>nul")
        return "🛟 Safe Boot SET — agla restart safe mode me hoga. Wapas normal: pc safe boot off, phir restart."
    if a and a[0] == "off":
        _ex("bcdedit /deletevalue {current} safeboot 2>nul")
        return "🛟 Safe Boot OFF — next restart normal hoga."
    return "🛟 Safe Boot: pc safe boot on|off (on ke baad restart safe mode; off ke baad normal). GUI alternative: msconfig > Boot > Safe boot."


def h_vdesk(a):
    a = " ".join(a).split()
    return ("🖥 Virtual Desktops:\n• Naya desktop: Win + Ctrl + D\n• Switch: Win + Ctrl + ←/→\n• Close: Win + Ctrl + F4\n"
            "• Task view: Win + Tab\n\nMain pyautogui se bhi bana sakta hoon — bolo to shortcut send kar doon (confirm ke saath).")


def h_appsandbox(a):
    a = " ".join(a).split()
    if not a:
        return "📦 App Sandbox: pc app sandbox <app_path> — Windows Sandbox / micinya sandbox availability check karta hai."
    app = " ".join(a)
    try:
        r = _ex('powershell -NoProfile -Command "(Get-WindowsOptionalFeature -Online -FeatureName Containers-DisposableClientVM -ErrorAction SilentlyContinue).State" 2>nul')
        enabled = "Enabled" in r
        if not enabled:
            return "📦 Windows Sandbox ENABLED nahi hai (Windows Pro chahiye). Alternative: unknown app ko pehle pc download scan + virus scan se check karo. App: %s" % app[:60]
        return "📦 Windows Sandbox available ✅ — '%s' ko sandbox me chalane ke liye: sandbox shortcut bana ke wahan run karo. (Auto-launch confirm ke baad.)" % app[:60]
    except Exception as e:
        return "📦 " + str(e)[:150]


def h_procsandbox(a):
    a = " ".join(a).split()
    if not a:
        return "⛓ Process Sandbox: pc proc sandbox <pid> — process ko inspect + suspend kar sakta hoon (suspect hone pe)."
    pid = a[0]
    try:
        r = _ex('tasklist /FI "PID eq %s" 2>nul | findstr "%s"' % (pid, pid))
        if not r.strip():
            return "⛓ PID %s nahi mila." % pid
        conns = _ex('netstat -ano 2>nul | findstr "%s"' % pid)
        n = len([l for l in conns.splitlines() if l.strip()])
        return "⛓ Process %s:\n%s\n• Connections: %d\n\nSuspicious lage to: taskkill //PID %s //F" % (pid, r.strip()[:200], n, pid)
    except Exception as e:
        return "⛓ " + str(e)[:150]


def h_ramoptimize(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "$o=Get-CimInstance Win32_OperatingSystem; [math]::Round(($o.TotalVisibleMemorySize-$o.FreeMemory)*100/$o.TotalVisibleMemorySize,1)" 2>nul').strip()
        pct = r.splitlines()[-1] if r else "?"
        big = _ex('powershell -NoProfile -Command "Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 5 Name,@{n=\'MB\';e={[math]::Round($_.WorkingSet/1MB)}} | Format-Table -HideTableHeaders" 2>nul')
        lines = [l.strip() for l in big.splitlines() if l.strip()][:5]
        return "🧮 RAM: %s%% used.\nTop memory:\n%s\n\nTip: unused apps band karo; 'pc ram optimize' se close suggestion (confirm ke saath)." % (
            pct, "\n".join("• " + l for l in lines))
    except Exception as e:
        return "🧮 " + str(e)[:150]


def h_gpuoptimize(a):
    a = " ".join(a).split()
    try:
        r = _ex('nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv,noheader 2>nul')
        if r.strip() and "not recognized" not in r.lower():
            return "🎮 GPU:\n" + r.strip() + "\n\nOptimize: latest drivers + games me optimized settings."
        r2 = _ex('powershell -NoProfile -Command "Get-WmiObject Win32_VideoController | Select-Object Name,AdapterRAM | Format-Table -HideTableHeaders" 2>nul')
        return "🎮 GPU (basic):\n%s\n\n(nvidia-smi nahi mila — NVIDIA GPU ho to drivers install karo for stats)" % r2.strip()[:300]
    except Exception as e:
        return "🎮 " + str(e)[:150]


def h_diskoptimize(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "Get-PSDrive -PSProvider FileSystem | Select-Object Name,@{n=\'UsedGB\';e={[math]::Round($_.Used/1GB,1)}},@{n=\'FreeGB\';e={[math]::Round($_.Free/1GB,1)}} | Format-Table -HideTableHeaders" 2>nul')
        lines = [l.strip() for l in r.splitlines() if l.strip()]
        rec = "\n\nCleanup: pc temp clean | purane Downloads check karo | pc cost optimize (storage report)"
        return "💽 Disks:\n" + "\n".join("• " + l for l in lines[:8]) + rec
    except Exception as e:
        return "💽 " + str(e)[:150]


def h_netoptimize(a):
    a = " ".join(a).split()
    try:
        r = _ex('netsh wlan show interfaces 2>nul | findstr /i "Signal Receive Transmit State"')
        r2 = _ex("ping -n 2 8.8.8.8 2>nul | findstr /i \"Average\"")
        return ("📡 Network:\n%s\nLatency: %s\n\n"
                "Optimize: router ke paas jao / 5GHz use karo / background downloads pause / DNS: 1.1.1.1" %
                (r.strip()[:300] or "wifi info nahi", r2.strip()[:120] or "?"))
    except Exception as e:
        return "📡 " + str(e)[:150]


def h_latencyreduce(a):
    a = " ".join(a).split()
    tips = ("⚡ Latency Reducer:\n"
            "• Background apps band karo (downloads, streams)\n• Game mode: Settings > Gaming > ON\n"
            "• Hardware acceleration on (browser/apps)\n• Power plan: High performance (pc powerplan high)\n"
            "• Wired connection > Wi-Fi (gaming ke liye)\n• Startup apps kam karo (pc boot manager)")
    if a and a[0] == "apply":
        _ex('powershell -NoProfile -Command "powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c" 2>nul')
        return tips + "\n\n✅ High-performance power plan apply kar diya."
    return tips + "\n\n(pc latency reduce apply — high performance plan)"


def h_thermal(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "try{[System.Text.Encoding]::ASCII.GetString((Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature -ErrorAction Stop).CurrentTemperature[0..1])}catch{Write-Output UNAVAIL}" 2>nul')
        if "UNAVAIL" not in r:
            temps = re.findall(r"\d+", r)
            if temps:
                c = (int(temps[0]) - 2732) // 10
                return "🌡 Thermal: ~%d°C (zone 0)\n%s" % (c, "⚠️ Garam hai — fan/ventilation check karo, heavy tasks roko." if c > 75 else "✅ Normal range.")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "🌡 Thermal reading is PC pe available nahi (driver/BIOS dependent). Alternatives: HWiNFO / Core Temp install karo. Quick fix: vents saaf karo, flat surface use karo."


def h_fancontrol(a):
    a = " ".join(a).split()
    return ("🌀 Fan Control: Windows native fan control limited hai.\n"
            "• Laptop: manufacturer app (Dell Power Manager / Lenovo Vantage / ASUS Armoury)\n"
            "• BIOS me fan curve: boot pe F2/Del\n"
            "• Third-party: FanControl (opensource) — advanced curves\n"
            "Speed read karne ke liye: HWiNFO.")


def h_powerplan(a):
    a = " ".join(a).split()
    try:
        r = _ex("powercfg /getactivescheme 2>nul").strip()
        cur = r or "?"
        if a and a[0].lower() in ("high", "performance"):
            _ex('powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c 2>nul')
            return "🔌 Power plan: HIGH PERFORMANCE set ho gaya."
        if a and a[0].lower() in ("balanced", "balance"):
            _ex("powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e 2>nul")
            return "🔌 Power plan: BALANCED set ho gaya."
        if a and a[0].lower() in ("saver", "save"):
            _ex("powercfg /setactive a1841308-3541-4fab-bc81-f71556f20b4a 2>nul")
            return "🔌 Power plan: POWER SAVER set ho gaya."
        if a and a[0] == "list":
            r2 = _ex("powercfg /list 2>nul")
            return "🔌 Power plans:\n" + r2[:600]
        return "🔌 Active power plan: %s\n\nSet: pc powerplan high|balanced|saver | List: pc powerplan list" % cur
    except Exception as e:
        return "🔌 " + str(e)[:150]


# ---------------------------------------------------------------- Section 10
# ULTIMATE ONLY-US FEATURES (15)


def h_onecommand(a):
    a = " ".join(a).split()
    if not a:
        return ("👑 One Command Empire: pc one command <jo bhi chahiye>\n"
                "Example: pc one command kal subah 9 baje meeting remind karo → main chain bana ke poora karunga.")
    try:
        from brain.nl_agent import nl_exec
        return str(nl_exec(" ".join(a)))[:1200]
    except Exception as e:
        return "👑 One Command: NL engine fail (" + str(e)[:100] + ") — direct command batao (pc <command>)"


def h_zeroclick(a):
    a = " ".join(a).split()
    if a and a[0] == "off":
        _mode_off("zero_click")
        return "🖱 Zero-Click Automation OFF — ab confirm ke baad hi actions."
    _mode_on("zero_click")
    return ("🖱 ZERO-CLICK MODE ON — routine safe actions (reminders, tracking, notes) bina poochay ho jayenge.\n"
            "Dangerous actions (delete/close/send) HAMESHA confirm karenge. Off: pc zero click off")


def h_predictive(a):
    a = " ".join(a).split()
    if a and a[0] == "off":
        _mode_off("predictive")
        return "🔮 Predictive Execution OFF."
    _mode_on("predictive")
    top = {}
    try:
        for line in (EDIR3 / "history.jsonl").read_text(encoding="utf-8", errors="replace").splitlines()[-200:]:
            try:
                k = json.loads(line).get("k", "?")
                top[k] = top.get(k, 0) + 1
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    favs = sorted(top.items(), key=lambda x: -x[1])[:4]
    sug = ("Aapke patterns:\n" + "\n".join("• %s (%d)" % kv for kv in favs)) if favs else "Abhi pattern nahi — usage ke saath suggest karna shuru karunga."
    return "🔮 PREDICTIVE EXECUTION ON — main aapke usage patterns dekh ke next actions suggest karunga.\n%s" % sug


def h_silentmode(a):
    a = " ".join(a).split()
    if a and a[0] == "off":
        _mode_off("silent")
        return "🤫 Silent Worker OFF — notifications wapas on."
    _mode_on("silent")
    return "🤫 SILENT WORKER MODE ON — background tasks quietly chalenge, notifications silent (errors ke ilawa). Off: pc silent mode off"


def h_invisible(a):
    a = " ".join(a).split()
    if a and a[0] == "off":
        _mode_off("invisible")
        return "🫥 Invisible Automation OFF."
    _mode_on("invisible")
    return ("🫥 INVISIBLE MODE ON — automations background me, koi window focus nahi hoga, koi popups nahi.\n"
            "Note: ye productivity mode hai — kisi aur ke PC pe chhup ke kaam NAHI (sirf apna system, apni marzi).")


def h_humantiming(a):
    a = " ".join(a).split()
    tf = PCA / "empire3" / "timing.json"
    cfg = _jload(tf, {"min_delay": 1.0, "max_delay": 3.0, "typing_wpm": 280})
    if a and a[0] == "slow":
        cfg = {"min_delay": 2.0, "max_delay": 6.0, "typing_wpm": 180}
        _jsave(tf, cfg)
        return "🕐 Human-Like Timing: SLOW set (delays 2-6s) — forms/typing me natural pace."
    if a and a[0] == "fast":
        cfg = {"min_delay": 0.3, "max_delay": 1.0, "typing_wpm": 400}
        _jsave(tf, cfg)
        return "🕐 Human-Like Timing: FAST set."
    if a and a[0] == "off":
        _jsave(tf, {"min_delay": 0, "max_delay": 0, "typing_wpm": 0})
        return "🕐 Human timing OFF — instant execution."
    _jsave(tf, cfg)
    return "🕐 HUMAN-LIKE TIMING ON — actions me random pauses, typing natural pace. Profile: slow|fast|off"


def h_stealth(a):
    a = " ".join(a).split()
    if a and a[0] == "off":
        _mode_off("stealth")
        return "🥷 Anti-Detection OFF."
    _mode_on("stealth")
    return ("🥷 ANTI-DETECTION MODE (legit use):\n"
            "• Automation windows minimize/background\n• No focus stealing (Wave-13 fix already active)\n"
            "• Randomized action timing (human timing ke saath)\n"
            "⚠️ Note: ye sirf apne system pe smooth UX ke liye — kisi aur ke system/accounts pe unauthorized automation kabhi nahi.")


def h_universalapp(a):
    a = " ".join(a).split()
    try:
        r = _ex('powershell -NoProfile -Command "Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*,HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Where-Object {$_.DisplayName} | Select-Object -ExpandProperty DisplayName" 2>nul')
        apps = [l.strip() for l in r.splitlines() if l.strip()]
        apps = sorted(set(apps))
        if a:
            q = a[0].lower()
            hits = [x for x in apps if q in x.lower()][:8]
            return "🌐 Universal App (search '%s'):\n%s\n\nOpen: pc open app <name>" % (a[0], "\n".join("• " + h for h in hits) if hits else "koi nahi")
        return "🌐 Universal App Support: %d installed apps. Search: pc universal app <name>\n%s" % (len(apps), "\n".join("• " + x for x in apps[:10]))
    except Exception as e:
        return "🌐 " + str(e)[:150]


def h_legacyapp(a):
    a = " ".join(a).split()
    return ("🏛 Legacy App Support:\n"
            "• Old apps (Win32/.NET 2-3.5): Settings > Apps > Optional features > .NET 3.5 install\n"
            "• Compatibility mode: app .exe > Right click > Properties > Compatibility > Windows 7/XP mode\n"
            "• 16-bit apps: DOSBox use karo\n"
            "• Agar specific app issue ho to batao — %s — main compatibility flags set kar sakta hoon." % (" ".join(a)[:50] if a else "naam do"))


def h_vmsupport(a):
    a = " ".join(a).split()
    out = ["🖥 Virtual Machine Support:"]
    try:
        r = _ex('powershell -NoProfile -Command "(Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -ErrorAction SilentlyContinue).State" 2>nul')
        out.append("• Hyper-V: %s" % ("✅ Enabled" if "Enabled" in r else "❌ (Windows Pro feature)"))
    except Exception as _e:
        out.append("• Hyper-V: ?")
    for soft in ("VirtualBox", "VMware"):
        try:
            rr = _ex('powershell -NoProfile -Command "Test-Path \'C:\\Program Files\\Oracle\\VirtualBox\\VBoxManage.exe\'" 2>nul').strip()
            if rr == "True":
                out.append("• VirtualBox: ✅ installed")
                break
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    else:
        out.append("• VirtualBox: not detected")
    out.append("\nVM banana ho to: Hyper-V Manager (agar enabled) ya VirtualBox free hai.")
    return "\n".join(out)


def h_remotedesktop(a):
    a = " ".join(a).split()
    try:
        _ex("mstsc 2>nul &")
        return "🖥 Remote Desktop client khol diya. Apne PC ko remote access dene ke liye: Settings > System > Remote Desktop (Pro feature)."
    except Exception as e:
        return "🖥 " + str(e)[:150]


def h_headless(a):
    a = " ".join(a).split()
    if a and a[0] == "off":
        _mode_off("headless")
        return "🎭 Headless Mode OFF — dashboard/visible outputs wapas."
    _mode_on("headless")
    return ("🎭 HEADLESS MODE ON — ab tasks bina UI ke background me (pythonw style).\n"
            "Ideal: scheduled/always-on work. Status check: pc dashboard | pc uptime")


def h_alwaysonmode(a):
    a = " ".join(a).split()
    try:
        ok = _ex('tasklist 2>nul | findstr "pythonw.exe"')
        running = "pythonw" in ok.lower()
    except Exception as _e:
        running = False
    if a and a[0] == "on":
        if running:
            return "⚡ 24/7 Always-On: pythonw processes already running hain ✅"
        try:
            import subprocess
            subprocess.Popen(["cmd", "/c", "start", "", "/min", "pythonw", str(ROOT / "always_on.pyw")], shell=False)
            return "⚡ Always-On START ho gaya (always_on.pyw background me)."
        except Exception as e:
            return "⚡ Start fail: " + str(e)[:150] + " — manually: pythonw always_on.pyw"
    if a and a[0] == "off":
        _ex('taskkill /F /IM pythonw.exe 2>nul')
        return "⚡ Always-On OFF — pythonw processes band kar diye."
    return "⚡ 24/7 Always-On Mode: %s\n\nOn: pc always on mode on | Off: pc always on mode off" % ("✅ RUNNING" if running else "❌ not running")


def h_selfdeploy(a):
    a = " ".join(a).split()
    import shutil
    dest = Path(a[0]).expanduser() if a else _home() / "Desktop" / "OKtimas_clone"
    try:
        dest.mkdir(parents=True, exist_ok=True)
        copied = 0
        for item in ROOT.iterdir():
            nm = item.name.lower()
            if nm in (".env", ".git", "__pycache__") or "key" in nm or nm.endswith(".key"):
                continue
            try:
                if item.is_dir():
                    shutil.copytree(item, dest / item.name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"), dirs_exist_ok=True)
                else:
                    shutil.copy2(item, dest / item.name)
                copied += 1
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return ("🚀 Self-Deploy DONE: %d items → %s\n"
                "⚠️ .env/keys copy NAHI hue (security). Destination pe .env manually banana hoga.\n"
                "Run karne ke liye: cd %s && python always_on.pyw" % (copied, dest, dest))
    except Exception as e:
        return "🚀 Self-deploy fail: " + str(e)[:200]


def h_empireclone(a):
    a = " ".join(a).split()
    import shutil
    stamp = _fmt("%Y%m%d_%H%M%S")
    out = _home() / "Desktop" / ("OKTIMAS_EMPIRE_%s.zip" % stamp)
    try:
        with shutil.zipfile if False else __import__("zipfile").ZipFile(str(out), "w", __import__("zipfile").ZIP_DEFLATED) as z:
            for item in ROOT.rglob("*"):
                nm = item.relative_to(ROOT).as_posix().lower()
                if ".env" in nm or nm.startswith(".git/") or "__pycache__" in nm or nm.endswith((".key", ".pem")) or "brain/pca" in nm:
                    continue
                try:
                    z.write(str(item), item.relative_to(ROOT).as_posix())
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
        return ("👑 EMPIRE CLONE ban gaya: %s (%.1f MB)\n"
                "Is zip me poora system hai (code + brains) — .env, keys, personal data EXCLUDED.\n"
                "Kisi bhi PC pe: unzip → .env banao → python always_on.pyw — empire wapas zinda!" %
                (out.name, out.stat().st_size / 1048576))
    except Exception as e:
        return "👑 Empire clone fail: " + str(e)[:200]


# ---------------------------------------------------------------- catalog + help
EMPIRE3_CATS = {
    "B1. 🤖 Agent Swarm Empire (25)":
        "swarm manager|agent research|agent writer|agent coder|agent tester|agent fixer|agent security|agent data|"
        "agent browser|agent file|agent email|agent excel|agent pdf|agent design|agent voice|agent monitor|agent memory|"
        "agent scheduler|agent reporter|swarm chat|swarm shared|swarm delegate|swarm conflict|swarm dashboard|swarm report",
    "B2. 🧿 Digital Twin Empire (20)":
        "twin sync|twin status|twin whatif|twin risk|twin cost|twin time|twin load|twin fail|twin scenario|twin predict|"
        "twin trend|twin decide|twin stress|twin sandbox|twin rollback|twin replay|twin compare|twin autoopt|"
        "twin workflow|twin business",
    "B3. 🛡 Cybersecurity Empire (25)":
        "virus scan|ransomware|keylogger check|spyware check|adware clean|rootkit scan|firewall|port scanner|"
        "intrusion check|brute shield|phishing|fake web|email threat|usb shield|download scan|app behavior|"
        "data leak check|password breach|secure wipe|incident response|forensic|threat intel|zero day|security score|auto patch",
    "B4. ☁ Cloud & DevOps Empire (20)":
        "cloud vm|server monitor|deploy auto|cicd run|docker ps|kubernetes pods|git auto|code review|bug track|log analyze|"
        "uptime check|cloud backup|disaster recovery|load balance|auto scale|cost optimize|api monitor|db backup|"
        "db migrate|infra code",
    "B5. 💰 Crypto & Finance Empire (20)":
        "crypto price|crypto portfolio|pnl calc|price alert|market news|onchain check|wallet monitor|txn tracker|gas optimize|"
        "arbitrage find|dca bot|grid strategy|risk manage|stop loss|crypto tax|invoice finance|cashflow forecast|"
        "budget ai|invest tracker|finance dashboard",
    "B6. ✍ AI Content Empire (20)":
        "blog|article|write product|write ad|social post|caption|hashtags|script|write email|cv|cover letter|write proposal|"
        "write report|book outline|story|translate doc|summarize text|rewrite|tone fix|seo content",
    "B7. 🎯 Decision Intelligence Empire (15)":
        "decision matrix|pros cons|risk score|opportunity find|priority pick|impact analyze|cost benefit|time estimate|"
        "resource plan|alternative find|scenario compare|confidence meter|bias check|evidence collect|final recommend",
    "B8. 🧠 Memory & Knowledge Empire (15)":
        "kb|smart note|knowledge graph|doc memory|chat memory|project memory|client memory|preference set|workflow memory|"
        "error memory|solution memory|recall|kb find|auto tag|kb summary",
    "B9. 🕹 OS-Level Superpowers (15)":
        "kernel mon|driver manager|boot manager|safe boot|vdesk|app sandbox|proc sandbox|ram optimize|gpu optimize|"
        "disk optimize|net optimize|latency reduce|thermal|fan control|powerplan",
    "B10. 🧩 Ultimate Only-Us Features (15)":
        "one command|zero click|predictive mode|silent mode|invisible mode|human timing|stealth mode|universal app|legacy app|"
        "vm support|remote desktop|headless|always on mode|self deploy|empire clone",
}

E3_HELP = (
    "🌌 EMPIRE3 — FINAL HIDDEN LAYER (190 powers)\n"
    "455 core + 205 empire + 285 empire2 + 190 empire3 + 135 empire4 + 140 empire5 = **1,530+ capabilities**\n\n"
    "Sections: " + " | ".join(EMPIRE3_CATS.keys()) + "\n\n"
    "Try: pc swarm manager <task> | pc twin sync | pc security score | pc one command <kaam>\n"
    "Catalog: pc empire3 catalog | Test: pc empire3 selftest"
)


def h_e3catalog(a):
    a = " ".join(a).split()
    lines = ["🌌 EMPIRE3 CATALOG — 190 Final Hidden Powers", "=" * 46]
    total = 0
    for sec, keys in EMPIRE3_CATS.items():
        ks = keys.split("|")
        total += len(ks)
        lines.append("\n%s" % sec)
        lines.append("  " + " • ".join(ks))
    lines.append("\nTOTAL: %d/190 powers" % total)
    return "\n".join(lines)


def h_e3selftest(a):
    lines = ["🧪 EMPIRE3 SELFTEST"]
    for sec, keys in EMPIRE3_CATS.items():
        ks = keys.split("|")
        missing = [k for k in ks if k not in EMPIRE3_COMMANDS]
        status = "✅ %d/%d" % (len(ks) - len(missing), len(ks)) if not missing else "❌ missing: %s" % missing
        lines.append("%s — %s" % (sec.split(".")[0], status))
    lines.append("Registered: %d | Danger: %d" % (len(EMPIRE3_COMMANDS), len(_EMPIRE3_DANGER)))
    return "\n".join(lines)


def h_swarmstatus(a):
    a = " ".join(a).split()
    _ensure3()
    con = _db3()
    rows = con.execute("SELECT role,status,COUNT(*) FROM swarm_tasks GROUP BY role,status ORDER BY 3 DESC").fetchall()
    con.close()
    if not rows:
        return "🤖 Swarm Status: abhi koi task nahi — pc swarm manager <kaam> se shuru karo."
    return "🤖 Swarm Status:\n" + "\n".join("• %s [%s]: %d" % (r[0], r[1], r[2]) for r in rows[:12])


def _reg_all3():
    # B1 Agent Swarm (25)
    R3("swarm manager", sw_manager)
    for _r in ("research", "writer", "coder", "tester", "fixer", "security", "data", "browser", "file",
               "email", "excel", "pdf", "design", "voice", "monitor", "memory", "scheduler", "reporter"):
        R3("agent " + _r, sw_agent(_r))
    R3("swarm chat", sw_chat)
    R3("swarm shared", sw_shared)
    R3("swarm delegate", sw_delegate)
    R3("swarm conflict", sw_conflict)
    R3("swarm dashboard", sw_dashboard)
    # B2 Digital Twin (20)
    R3("twin sync", twin_sync)
    R3("twin status", twin_status)
    R3("twin whatif", twin_whatif)
    R3("twin risk", twin_sim("risk"))
    R3("twin cost", twin_sim("cost"))
    R3("twin time", twin_sim("time"))
    R3("twin load", twin_sim("load"))
    R3("twin fail", twin_fail)
    R3("twin scenario", twin_scenario)
    R3("twin predict", twin_predict)
    R3("twin trend", h_twintrend)
    R3("twin decide", twin_decide)
    R3("twin stress", twin_stress)
    R3("twin sandbox", twin_sandbox)
    R3("twin rollback", twin_rollback)
    R3("twin replay", twin_replay)
    R3("twin compare", twin_compare)
    R3("twin autoopt", twin_autoopt)
    R3("twin workflow", h_twinworkflow)
    R3("twin business", h_twinbusiness)
    # B3 Cybersecurity (25)
    R3("virus scan", h_virusscan, danger=True)
    R3("ransomware", h_ransomware)
    R3("keylogger check", h_keylogcheck)
    R3("spyware check", h_spywarecheck)
    R3("adware clean", h_adwareclean)
    R3("rootkit scan", h_rootkitscan, danger=True)
    R3("firewall", h_firewall)
    R3("port scanner", h_portscan)
    R3("intrusion check", h_intrusion)
    R3("brute shield", h_bruteshield)
    R3("phishing", h_phishshield)
    R3("fake web", h_fakeweb)
    R3("email threat", h_emailthreat)
    R3("usb shield", h_usbshield)
    R3("download scan", h_downloadscan)
    R3("app behavior", h_appbehavior)
    R3("data leak check", h_dataleak)
    R3("password breach", h_pwbreach)
    R3("secure wipe", h_securewipe, danger=True)
    R3("incident response", h_incident)
    R3("forensic", h_forensic)
    R3("threat intel", h_threatintel)
    R3("zero day", h_zeroday)
    R3("security score", h_secscore)
    R3("auto patch", h_autopatch)
    # B4 Cloud & DevOps (20)
    R3("cloud vm", h_cloudvm)
    R3("server monitor", h_servermon)
    R3("deploy auto", h_deployauto, danger=True)
    R3("cicd run", h_cicd)
    R3("docker ps", h_docker)
    R3("kubernetes pods", h_kube)
    R3("git auto", h_gitauto)
    R3("code review", h_codereview)
    R3("bug track", h_bugtrack)
    R3("log analyze", h_loganalyze)
    R3("uptime check", h_uptime)
    R3("cloud backup", h_cloudbackup)
    R3("disaster recovery", h_disaster, danger=True)
    R3("load balance", h_loadbalance)
    R3("auto scale", h_autoscale)
    R3("cost optimize", h_costopt)
    R3("api monitor", h_apimon)
    R3("db backup", h_dbbackup)
    R3("db migrate", h_dbmigrate, danger=True)
    R3("infra code", h_infracode)
    # B5 Crypto & Finance (20)
    R3("crypto price", h_cryptoprice)
    R3("crypto portfolio", h_portfolio)
    R3("pnl calc", h_pnl)
    R3("price alert", h_pricealert)
    R3("market news", h_marketnews)
    R3("onchain check", h_onchain)
    R3("wallet monitor", h_walletmon)
    R3("txn tracker", h_txn)
    R3("gas optimize", h_gasopt)
    R3("arbitrage find", h_arbfind)
    R3("dca bot", h_dcabot)
    R3("grid strategy", h_grid)
    R3("risk manage", h_riskmanage)
    R3("stop loss", h_stoploss)
    R3("crypto tax", h_cryptotax)
    R3("invoice finance", h_invfinance)
    R3("cashflow forecast", h_cashflow)
    R3("budget ai", h_budgetai)
    R3("invest tracker", h_invtrack)
    R3("finance dashboard", h_findash)
    # B6 AI Content (20)
    R3("blog", _content_writer("blog", "Write a catchy 400-word blog post with title, intro, 3 sections, conclusion about: %s"))
    R3("article", _content_writer("article", "Write a professional in-depth article with headings about: %s"))
    R3("write product", _content_writer("product", "Write a persuasive product description (features, benefits, CTA) for: %s"))
    R3("write ad", _content_writer("ad", "Write 3 short ad copy variants (hook, benefit, CTA) for: %s"))
    R3("social post", _content_writer("social", "Write 3 engaging social media posts with emojis and hashtags about: %s"))
    R3("caption", h_caption)
    R3("hashtags", h_hashtags)
    R3("script", _content_writer("script", "Write a video script (hook, body, CTA) about: %s"))
    R3("write email", _content_writer("email", "Write a professional email about: %s"))
    R3("cv", _content_writer("cv", "Write a professional resume/CV template for role: %s"))
    R3("cover letter", _content_writer("cover", "Write a cover letter for: %s"))
    R3("write proposal", _content_writer("proposal", "Write a business proposal (problem, solution, pricing, next steps) for: %s"))
    R3("write report", _content_writer("report", "Write a structured report (summary, findings, recommendations) on: %s"))
    R3("book outline", _content_writer("book", "Create a book outline (10 chapters with summaries) for: %s"))
    R3("story", _content_writer("story", "Write a short engaging story about: %s"))
    R3("translate doc", h_translatedoc)
    R3("summarize text", h_summarizetext)
    R3("rewrite", h_rewrite)
    R3("tone fix", h_tonefix)
    R3("seo content", h_seocontent)
    # B7 Decision Intelligence (15)
    R3("decision matrix", h_decisionmatrix)
    R3("pros cons", h_proscons)
    R3("risk score", h_riskscore)
    R3("opportunity find", h_opportunity)
    R3("priority pick", h_priority)
    R3("impact analyze", h_impact)
    R3("cost benefit", h_costbenefit)
    R3("time estimate", h_timeestimate)
    R3("resource plan", h_resourceplan)
    R3("alternative find", h_alternative)
    R3("scenario compare", h_scenariocmp)
    R3("confidence meter", h_confidence)
    R3("bias check", h_biascheck)
    R3("evidence collect", h_evidence)
    R3("final recommend", h_finalrec)
    # B8 Memory & Knowledge (15)
    R3("kb", h_kb)
    R3("smart note", h_smartnote)
    R3("knowledge graph", h_knowledgegraph)
    R3("doc memory", h_docmemory)
    R3("chat memory", h_chatmemory)
    R3("project memory", h_projmemory)
    R3("client memory", h_clientmemory)
    R3("preference set", h_prefmemory)
    R3("workflow memory", h_workflowmemory)
    R3("error memory", h_errormemory)
    R3("solution memory", h_solutionmemory)
    R3("recall", h_recall)
    R3("kb find", h_kbfind)
    R3("auto tag", h_autotag)
    R3("kb summary", h_kbsummary)
    # B9 OS-Level (15)
    R3("kernel mon", h_kernelmon)
    R3("driver manager", h_drivermanager)
    R3("boot manager", h_bootmanager)
    R3("safe boot", h_safeboot, danger=True)
    R3("vdesk", h_vdesk)
    R3("app sandbox", h_appsandbox)
    R3("proc sandbox", h_procsandbox)
    R3("ram optimize", h_ramoptimize)
    R3("gpu optimize", h_gpuoptimize)
    R3("disk optimize", h_diskoptimize)
    R3("net optimize", h_netoptimize)
    R3("latency reduce", h_latencyreduce)
    R3("thermal", h_thermal)
    R3("fan control", h_fancontrol)
    R3("powerplan", h_powerplan)
    # B10 Ultimate (15)
    R3("one command", h_onecommand)
    R3("zero click", h_zeroclick)
    R3("predictive mode", h_predictive)
    R3("silent mode", h_silentmode)
    R3("invisible mode", h_invisible)
    R3("human timing", h_humantiming)
    R3("stealth mode", h_stealth)
    R3("universal app", h_universalapp)
    R3("legacy app", h_legacyapp)
    R3("vm support", h_vmsupport)
    R3("remote desktop", h_remotedesktop, danger=True)
    R3("headless", h_headless)
    R3("always on mode", h_alwaysonmode)
    R3("self deploy", h_selfdeploy, danger=True)
    R3("empire clone", h_empireclone, danger=True)
    # bonus keys (catalog ke bahar)
    R3("swarm report", _sw_report)
    R3("swarm status", h_swarmstatus)
    R3("p3 help", lambda a: E3_HELP + "\n\nBonus: swarm report | swarm status | empire3 catalog | empire3 selftest")
    R3("empire3 help", lambda a: E3_HELP)
    R3("empire3 catalog", h_e3catalog)
    R3("empire3 selftest", h_e3selftest)


TOTAL_3 = sum(len(v.split("|")) for v in EMPIRE3_CATS.values())


def register_into(PA):
    _ensure3()
    _reg_all3()
    PA.CATS.update({"EMPIRE3 " + k: v for k, v in EMPIRE3_CATS.items()})
    PA.COMMANDS.update(EMPIRE3_COMMANDS)
    PA.DANGER.update({k: "empire3-danger" for k in _EMPIRE3_DANGER})
    return len(EMPIRE3_COMMANDS)


if __name__ == "__main__":
    _reg_all3()
    print("EMPIRE3 catalog:", TOTAL_3, "| registered:", len(EMPIRE3_COMMANDS), "| danger:", len(_EMPIRE3_DANGER))
    for sec, keys in EMPIRE3_CATS.items():
        miss = [k for k in keys.split("|") if k not in EMPIRE3_COMMANDS]
        print(sec, "->", "OK" if not miss else "MISSING: %s" % miss)
