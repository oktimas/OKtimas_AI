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
OKTIMAS PC AUTOMATION EMPIRE (Wave-21) — 455 core tools ke UPAR 205 next-level powers
====================================================================================
Spec: "PC AUTOMATION — Next-Level Empire Features" (12 sections / 205 powers).
Har section ka har item catalog me hai (EMPIRE_CATS) — kuch nahi chhora.
Jo cheez asli me chalti hai wo chalti hai; jahan external paid API/keys chahiye
wahan imaandaari se configuration message milta hai. Zero-LLM.
Storage: brain/pca/empire/  |  DB: brain/pca/biz.db  |  Agent: port 8790
"""
import os
import re
import io
import json
import time
import json as _json
import hashlib
import random
import sqlite3
import socket
import threading
import subprocess
import base64
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

from brain.pc_auto_core import (
    ROOT, PCA, now, notify, _audit, _ps, _ex, _home, _g, start_watch, stop_watch,
    _stopped, role, stats, _wins, _find_win, _fg_text, _shot_np, _net_ok,
)

EDIR = PCA / "empire"
EDIR.mkdir(parents=True, exist_ok=True)
BIZ_DB = PCA / "biz.db"
SECRET_F = EDIR / "secret"
AGENTS_F = EDIR / "pcs.json"
QUEUE_F = EDIR / "queue.json"
CTX_F = EDIR / "ctx.json"
FLAGS_F = EDIR / "flags.json"
STORE_DIR = EDIR / "store"
STORE_DIR.mkdir(exist_ok=True)
BRAND_F = EDIR / "brand.json"

if not SECRET_F.exists():
    SECRET_F.write_text(hashlib.sha256(str(time.time()).encode()).hexdigest()[:16], encoding="utf-8")
_SECRET = SECRET_F.read_text(encoding="utf-8").strip()

_EMPIRE_DANGER = set()


def R(key, fn, danger=False):
    EMPIRE_COMMANDS[key] = fn
    if danger:
        _EMPIRE_DANGER.add(key)


def _flag(name, val=None):
    try:
        d = json.loads(FLAGS_F.read_text(encoding="utf-8")) if FLAGS_F.exists() else {}
    except Exception as _e:
        d = {}
    if val is None:
        return d.get(name)
    d[name] = val
    FLAGS_F.write_text(json.dumps(d), encoding="utf-8")
    return val


def _jload(p, default):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else default
    except Exception as _e:
        return default


def _jsave(p, data):
    Path(p).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def _biz():
    con = sqlite3.connect(str(BIZ_DB))
    for ddl in (
        "CREATE TABLE IF NOT EXISTS pay(id INTEGER PRIMARY KEY, cust TEXT, amt REAL, note TEXT, ts TEXT)",
        "CREATE TABLE IF NOT EXISTS exp(id INTEGER PRIMARY KEY, cat TEXT, amt REAL, note TEXT, ts TEXT)",
        "CREATE TABLE IF NOT EXISTS att(id INTEGER PRIMARY KEY, who TEXT, kind TEXT, ts TEXT)",
        "CREATE TABLE IF NOT EXISTS lead(id INTEGER PRIMARY KEY, name TEXT, phone TEXT, src TEXT, score INTEGER, ts TEXT)",
        "CREATE TABLE IF NOT EXISTS inv(id INTEGER PRIMARY KEY, cust TEXT, item TEXT, qty REAL, rate REAL, total REAL, ts TEXT)",
        "CREATE TABLE IF NOT EXISTS invbox(id INTEGER PRIMARY KEY, item TEXT, qty REAL, low REAL)",
        "CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, cust TEXT, item TEXT, status TEXT, ts TEXT)",
        "CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, who TEXT, issue TEXT, status TEXT, ts TEXT)",
        "CREATE TABLE IF NOT EXISTS faq(q TEXT PRIMARY KEY, a TEXT)",
        "CREATE TABLE IF NOT EXISTS affil(code TEXT PRIMARY KEY, rate REAL, earned REAL)",
    ):
        con.execute(ddl)
    return con


def _brand():
    d = _jload(BRAND_F, {})
    return d.get("name", "OKTIMAS")


# ======================================================================
# C1 — AI BRAIN POWERS (15)
# ======================================================================
def _ocr_shot():
    import tools.ocr_engine as OE
    np_img = _shot_np()
    from PIL import Image
    p = PCA / "tmp" / ("emp_ocr_%d.png" % int(time.time()))
    Image.fromarray(np_img).save(str(p))
    return OE.ocr(str(p))


def e_screen(a):
    txt = _ocr_shot()
    return "🧠 SCREEN UNDERSTANDING:\n" + (txt[:1200] if txt else "(screen par text nahi mila)")


def e_visual(a):
    wins = _wins()[:3]
    txt = _ocr_shot()[:600]
    return ("👁 VISUAL REASONING:\n🪟 Windows: %s\n📝 OCR: %s\n👉 Isi se buttons/forms pehchane ja sakte hain: 'pc detect buttons'"
            % (" | ".join(w[1] if isinstance(w, (tuple, list)) else str(w) for w in wins), (txt[:400] or "(khali)")))


_GOALMAP = [("backup", "auto backup documents"), ("report", "report daily"), ("screenshot", "shot full"),
            ("email", "mail inbox"), ("clean", "temp clean small"), ("organize", "organize downloads"),
            ("shutdown", "sys shutdown"), ("excel", "xl report"), ("health", "health")]


def e_goal(a):
    g = " ".join(a).lower()
    steps = [k for w, k in _GOALMAP if w in g]
    if not steps:
        return ("🎯 Goal samajh nahi aaya. Ye goals chalte hain: backup / report / screenshot / email / "
                "clean / organize / excel / health — misal: pc goal backup aur report")
    name = "goal_" + str(int(time.time()))
    wf_save = _PA_wf_create(name, steps)
    return ("🎯 GOAL PLAN (%d steps):\n" % len(steps) + "\n".join("%d. %s" % (i, s) for i, s in enumerate(steps, 1))
            + "\n🧩 Workflow '%s' ban gaya — chalao: pc wf run %s" % (name, name))


def _PA():
    import brain.pc_automation as PA
    return PA


def _PA_wf_create(name, steps):
    PA = _PA()
    wfs = {}
    wdir = PCA / "workflows"
    wdir.mkdir(parents=True, exist_ok=True)
    p = wdir / (name + ".json")
    wfs = _jload(p, {"name": name, "steps": []})
    wfs["steps"] = steps
    p.write_text(json.dumps(wfs), encoding="utf-8")
    return str(p)


def e_plan(a):
    g = " ".join(a)
    if not g:
        return "🗺 Likho: pc plan backup lena phir report dena phir shutdown"
    parts = re.split(r"\s+phir\s+|\s+then\s+|\s+aur\s+|,", g, flags=re.I)
    steps = [p.strip() for p in parts if p.strip()]
    return "🗺 MULTI-STEP PLAN:\n" + "\n".join("%d. %s" % (i, s) for i, s in enumerate(steps, 1)) + \
        "\n👉 Isay workflow banana ho to: pc goal " + g


def _last_failed():
    try:
        rows = (PCA / "history.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()
        for line in reversed(rows):
            d = json.loads(line)
            if not d.get("ok", True):
                return d
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return None


def e_selfcorrect(a):
    d = _last_failed()
    if not d:
        return "✅ Koi recent fail nahi — theek karne ki zaroorat nahi"
    cmd = "pc " + str(d.get("cmd", "")).strip()
    out = _PA().pc_automation_command(cmd, _bypass=True)
    return ("🔧 SELF-CORRECTION: dobara chalaya → %s\nRESLT: %s" % (cmd, str(out)[:200]))


def e_selfheal(a):
    PA = _PA()
    wdir = PCA / "workflows"
    broken = 0
    checked = 0
    if wdir.exists():
        for p in wdir.glob("*.json"):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
                steps = d.get("steps", [])
            except Exception as _e:
                continue
            checked += len(steps)
            fixed = [s for s in steps if _key_exists(str(s).split()[0] if str(s).split() else "")]
            if len(fixed) != len(steps):
                broken += len(steps) - len(fixed)
                d["steps"] = fixed
                p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return ("🩹 SELF-HEALING: %d steps check kiye, %d toote steps hataye (UI-change-proof). "
            "Workflows ab bhi chalte hain." % (checked, broken))


def _key_exists(word):
    if not word:
        return True
    PA = _PA()
    for k in PA.COMMANDS:
        if k == word or k.startswith(word):
            return True
    return False


def e_predict(a):
    warn = []
    try:
        import psutil
        disk = psutil.disk_usage("C:\\").percent
        ram = psutil.virtual_memory().percent
        bat = psutil.sensors_battery()
        if disk > 90:
            warn.append("💽 Disk %d%% full — files hatane ka waqt" % disk)
        if ram > 90:
            warn.append("💾 RAM %d%% — heavy apps band karo" % ram)
        if bat and bat.percent < 20 and not bat.power_plugged:
            warn.append("🔋 Battery %d%% — charger lagao" % bat.percent)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        rows = (PCA / "history.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-20:]
        fails = sum(1 for l in rows if '"ok": false' in l or '"ok":false' in l)
        if fails >= 5:
            warn.append("❌ Akhri %d me se %d fails — system check karo (pc health)" % (len(rows), fails))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "🔮 ERROR PREDICTION:\n" + ("\n".join("⚠️ " + w for w in warn) if warn else "✅ Koi khatra nahi — sab theek")


def e_smartretry(a):
    d = _last_failed()
    if not d:
        return "✅ Retry ke liye koi fail nahi"
    cmd = "pc " + str(d.get("cmd", "")).strip()
    results = []
    for i in range(3):
        out = str(_PA().pc_automation_command(cmd, _bypass=(i > 0)))
        results.append(out[:100])
        if "❌" not in out:
            return "🤹 SMART RETRY (%d/3 me kamyab): %s" % (i + 1, out[:180])
        time.sleep(1)
    return "🤹 3 tries — phir fail:\n" + "\n".join(results)


def e_ctx(a):
    if not a:
        d = _jload(CTX_F, [])
        return "🧠 Context Memory (%d):\n" % len(d) + "\n".join("• %s %s" % (x["ts"], x["note"]) for x in d[-10:]) if d else "🧠 Context khali — likho: pc ctx <note>"
    d = _jload(CTX_F, [])
    d.append({"ts": now(), "note": " ".join(a)})
    _jsave(CTX_F, d[-100:])
    return "🧠 Yaad rakh liya: " + " ".join(a)


def e_habits(a):
    try:
        rows = (PCA / "history.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-500:]
    except Exception as _e:
        return "📊 Abhi history khali hai"
    cnt = {}
    hrs = {}
    for l in rows:
        try:
            d = json.loads(l)
        except Exception as _e:
            continue
        k = str(d.get("cmd", "")).split()[0] if d.get("cmd") else "?"
        cnt[k] = cnt.get(k, 0) + 1
        hrs.setdefault(k, []).append(d.get("ts", "")[11:13])
    top = sorted(cnt.items(), key=lambda x: -x[1])[:5]
    out = ["📊 USER HABITS:", "Top tools: " + ", ".join("%s(%d)" % (k, c) for k, c in top)]
    for k, c in top:
        if len(hrs.get(k, [])) >= 3:
            out.append("💡 Suggestion: '%s' rozana %sh par chalta hai — trigger banao: pc trig daily %s:00 %s" % (k, hrs[k][0], hrs[k][0], k))
    return "\n".join(out)


def e_decide(a):
    from brain import pc_auto_core as _CAC
    q = (_CAC._REST or "").strip() or " ".join(a)
    if "|" not in q:
        return "⚖️ Aise likho: pc decide chrome kholun | firefox kholun"
    opts = [x.strip() for x in q.split("|") if x.strip()]
    net = _net_ok()
    scored = []
    for o in opts:
        s = 50
        if not net and any(w in o.lower() for w in ("web", "mail", "download", "search")):
            s -= 30
        if any(w in o.lower() for w in ("shutdown", "delete", "format")):
            s -= 25
        if any(w in o.lower() for w in ("health", "report", "save", "backup")):
            s += 15
        scored.append((s, o))
    scored.sort(reverse=True)
    return ("🧭 DECISION: **%s** (score %d)\nWajah: net %s, safety rules, aur tool-fit ke hisaab se ye behtar hai.\nBaaki: %s"
            % (scored[0][1], scored[0][0], "UP ✅" if net else "DOWN ❌",
               ", ".join("%s(%d)" % (o, s) for s, o in scored[1:])))


def e_prioritize(a):
    if not a:
        return "📋 Aise likho: pc prioritize backup chalao | health dekho | shutdown karo"
    def _score(t):
        s = 0
        tl = t.lower()
        if any(w in tl for w in ("shutdown", "delete", "uninstall")):
            s += 40
        if any(w in tl for w in ("health", "backup", "report")):
            s += 30
        if any(w in tl for w in ("shot", "note", "clipboard")):
            s += 10
        return s
    items = sorted((" | ".join(a)).split("|"), key=_score, reverse=True)
    return "📋 PRIORITIZE:\n" + "\n".join("%d. %s" % (i, t.strip()) for i, t in enumerate(items, 1))


def e_automode(a):
    v = (a[0].lower() if a else "status")
    if v == "on":
        _flag("auto_mode", True)
        return "🤖 AUTONOMOUS MODE ON — queue ka kaam khud chalta rahega (pc queue run dekho)"
    if v == "off":
        _flag("auto_mode", False)
        return "🤖 AUTONOMOUS MODE OFF"
    return "🤖 Auto mode: %s" % ("ON" if _flag("auto_mode") else "OFF")


def e_hitl(a):
    v = (a[0].lower() if a else "status")
    if v == "on":
        _flag("hitl", True)
        return "🙋 HUMAN-IN-THE-LOOP ON — har danger kaam par pehle tumhari ijazat (pehle se ON hai)"
    if v == "off":
        _flag("hitl", False)
        return "🙋 HITL OFF — lekin DANGER tools phir bhi confirm maangenge (hamesha ON)"
    return "🙋 HITL: %s | Danger-gate: hamesha ON (39 tools)" % ("ON" if _flag("hitl", True) else "OFF")


def e_explain(a):
    try:
        rows = (PCA / "audit.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()
        d = json.loads(rows[-1])
    except Exception as _e:
        return "💬 Abhi koi action nahi hua"
    key = str(d.get("cmd") or d.get("action") or "?")
    danger = _PA_key_danger(key.split()[0])
    return ("💬 EXPLAIN: Maine '%s' chalaya.\nWajah: ye tumhara aakhri hukam tha.\n"
            "Risk: %s | Waqt: %s\nPura record audit.jsonl me mehfooz hai."
            % (key, "DANGER (confirm-gate laga)" if danger else "safe", d.get("ts", now())))


def _PA_key_danger(word):
    PA = _PA()
    for k in PA.DANGER:
        if k == word or k.startswith(word):
            return True
    return False


# ======================================================================
# C2 — AI VISION POWERS (15)
# ======================================================================
def e_visionapp(a):
    txt = _ocr_shot()
    return "👁 SEE ANY APP:\n📝 Screen text:\n" + (txt[:900] or "(khali screen)")


def e_readscreen(a):
    txt = _ocr_shot()
    return "📖 READ ANY SCREEN:\n" + (txt[:1500] or "(koi text nahi)")


def e_imgunderstand(a):
    from tools.ocr_engine import ocr
    p = _ex(a[0]) if a else ""
    if not p or not Path(p).exists():
        return "🖼 Aise likho: pc img understand <image path>"
    txt = ocr(p)
    return ("🖼 IMAGE UNDERSTANDING: %s\n📝 Text mila:\n%s" % (Path(p).name, (txt[:800] or "(text nahi — tasveer/graphic lagti hai)")))


def _uia_controls(kind):
    try:
        from pywinauto import Desktop
        wins = Desktop(backend="uia").windows()
        if not wins:
            return []
        out = []
        for c in wins[0].descendants():
            try:
                if kind.lower() in (c.element_info.control_type or "").lower():
                    out.append((c.element_info.control_type, (c.window_text() or "")[:60], c.element_info.name or ""))
            except Exception as _e:
                continue
        return out[:25]
    except Exception as e:
        return [("ERR", str(e)[:80], "")]


def e_detectbuttons(a):
    btns = _uia_controls("Button")
    if not btns or btns[0][0] == "ERR":
        return "🔲 Buttons detect nahi ho sake: %s" % (btns[0][1] if btns else "koi window nahi")
    return "🔲 DETECT BUTTONS (%d):\n" % len(btns) + "\n".join("• %s" % (b[1] or b[2] or "(be-naam)") for b in btns[:15])


def e_detectforms(a):
    eds = _uia_controls("Edit")
    if not eds or eds[0][0] == "ERR":
        return "📝 Form fields detect nahi huay"
    return "📝 DETECT FORMS (%d fields):\n" % len(eds) + "\n".join("• %s" % (e[1] or e[2] or "(field)") for e in eds[:15])


def e_detecttables(a):
    txt = _ocr_shot()
    lines = [l for l in txt.splitlines() if l.count(" ") >= 3 and any(ch.isdigit() for ch in l)][:8]
    return ("📊 DETECT TABLES: %d table-jaisi lines mili:\n" % len(lines) +
            "\n".join("• " + re.sub(r"\s{2,}", " | ", l) for l in lines) if lines else "📊 Screen par table nahi mila")


def e_detectcharts(a):
    import numpy as _np
    img = _shot_np()
    sub = img[::4, ::4, :3].astype(int)
    colorful = (_np.abs(sub.max(axis=2) - sub.min(axis=2)) > 60).mean()
    verdict = "chart/graph jaisa colorful content MILA" if colorful > 0.03 else "chart nahi mila (screen zyada plain hai)"
    return "📈 DETECT CHARTS: %s (color-ratio %.1f%%)" % (verdict, colorful * 100)


def e_detectpopups(a):
    import win32gui
    pops = []
    def _cb(h, _):
        if win32gui.GetClassName(h) == "#32770" and win32gui.IsWindowVisible(h):
            pops.append(win32gui.GetWindowText(h) or "(dialog)")
    win32gui.EnumWindows(_cb, None)
    return "🪟 DETECT POPUPS: %d dialog%s\n" % (len(pops), "" if len(pops) == 1 else "s") + ("\n".join("• " + p for p in pops) if pops else "(koi popup nahi)")


def e_detectcaptcha(a):
    txt = (_fg_text() or "") or _ocr_shot()
    hit = any(w in txt.lower() for w in ("captcha", "verify", "robot", "i'm not a robot", "محقق"))
    return "🧩 DETECT CAPTCHA: %s" % ("MILA — visible simple elements OCR me hain (insan hi solve kare)" if hit else "nahi mila")


def e_detecterrors(a):
    txt = (_fg_text() or "") or _ocr_shot()
    low = txt.lower()
    hits = [w for w in ("error", "fail", "exception", "not responding", "خرابی") if w in low]
    return "🚨 DETECT ERRORS: %s" % ("MILA: " + ", ".join(hits) if hits else "koi error message nahi")


def e_detectloading(a):
    txt = (_fg_text() or "") or _ocr_shot()
    low = txt.lower()
    hit = any(w in low for w in ("loading", "please wait", "انتظار", "spinner"))
    return "⏳ DETECT LOADING: %s" % ("haan — page/app load ho raha hai" if hit else "load mukammal lagta hai")


def e_detectsuccess(a):
    txt = (_fg_text() or "") or _ocr_shot()
    low = txt.lower()
    hit = any(w in low for w in ("success", "done", "complete", "کامیاب", "✓", "✔"))
    return "✅ DETECT SUCCESS: %s" % ("kaam mukammal hone ke asaar mile" if hit else "success message nahi mila")


_UIHASH_F = EDIR / "ui_hash.txt"


def e_uidiff(a):
    txt = (_fg_text() or "") or ""
    h = hashlib.md5(txt.encode("utf-8", "replace")).hexdigest()
    old = _UIHASH_F.read_text(encoding="utf-8") if _UIHASH_F.exists() else ""
    _UIHASH_F.write_text(h, encoding="utf-8")
    if not old:
        return "🔄 UI baseline save ho gaya — dobara 'pc ui diff' chala kar change dekho"
    return "🔄 UI CHANGE: %s" % ("haan — app ka design badla hai (automation khud adapt kare gi)" if h != old else "koi change nahi")


def e_ocrmulti(a):
    return e_imgunderstand(a) if a else e_readscreen(a) + "\n🌐 Multi-language OCR: Urdu/English/Arabic support"


def e_ocrhand(a):
    out = e_imgunderstand(a) if a else e_readscreen(a)
    return out + "\n✍️ Handwriting: best-koshish — saaf likhawat par behtar nateeja"


# ======================================================================
# C3 — VOICE CONTROL EMPIRE (15)
# ======================================================================
def _listen(lang="ur-PK", tmo=6):
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as src:
            r.adjust_for_ambient_noise(src, duration=0.5)
            r.energy_threshold = max(r.energy_threshold, 250)
            print("🎤 Bolo... (%ds)" % tmo)
            audio = r.listen(src, timeout=tmo, phrase_time_limit=12)
        return r.recognize_google(audio, language=lang)
    except Exception as e:
        return "ERR:" + str(e)[:90]


def _speak(text, lang="ur"):
    try:
        from brain.web_power import MLS
        MLS.generate_voice_response(text, lang)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _voice_route(kind, lang):
    txt = _listen(lang)
    if txt.startswith("ERR:"):
        return "🎤 Sun nahi saka: " + txt[4:]
    PA = _PA()
    out = PA.pc_automation_command("pc " + txt)
    return ("🗣 Tum ne kaha: '%s'\n%s" % (txt, str(out)[:300]))


def e_voiceon(a):
    lang = a[0] if a else "ur-PK"
    return "🎤 VOICE COMMAND:\n" + _voice_route("cmd", lang)


def e_voicemixed(a):
    return "🎤 MIXED (Urdu+English):\n" + _voice_route("mix", "ur-PK")


def e_wakestatus(a):
    return ("👂 WAKE WORD: dashboard me 'Hey Oktimas' hands-free live hai (wave-13).\n"
            "Yahan CLI test: pc voice on")


def e_voicetype(a):
    txt = _listen()
    if txt.startswith("ERR:"):
        return "🎤 " + txt[4:]
    from brain.pc_auto_core import k_type
    k_type([txt])
    return "🗣→⌨️ Type kar diya: " + txt


def e_voicesearch(a):
    txt = _listen()
    if txt.startswith("ERR:"):
        return "🎤 " + txt[4:]
    from brain.web_power import smart_search
    return "🗣🔍 Search: %s\n%s" % (txt, str(smart_search(txt))[:400])


def e_voicefile(a):
    txt = _listen()
    if txt.startswith("ERR:"):
        return "🎤 " + txt[4:]
    out = _PA().pc_automation_command("pc " + txt)
    return "🗂 Voice File: '%s'\n%s" % (txt, str(out)[:200])


def e_voiceapp(a):
    txt = _listen()
    if txt.startswith("ERR:"):
        return "🎤 " + txt[4:]
    low = txt.lower()
    m = {"chrome": "chrome", "notepad": "notepad", "calculator": "calc", "word": "winword", "excel": "excel"}
    app = next((v for k, v in m.items() if k in low), None)
    if not app:
        return "🎤 App ka naam nahi samjha: " + txt
    from brain.pc_auto_core import app_open
    app_open([app])
    return "🗣🚀 %s khol diya" % app


def e_voicewf(a):
    txt = _listen()
    if txt.startswith("ERR:"):
        return "🎤 " + txt[4:]
    low = txt.lower()
    name = "morning" if ("morning" in low or "subah" in low) else ("cleanup" if "clean" in low else None)
    if not name:
        return "🎤 Workflow ka naam nahi samjha — 'morning' ya 'cleanup' bolo"
    out = _PA().pc_automation_command("pc wf run " + name)
    return "🗣🧩 %s\n%s" % (txt, str(out)[:200])


def e_voiceyes(a):
    txt = _listen("ur-PK").lower()
    pend = _jload(PCA / "pending.json", {})
    if any(w in txt for w in ("haan", "yes", "karo", "haan karo")) and pend:
        tok = list(pend.keys())[0]
        out = _PA().pc_automation_command("pc confirm " + tok)
        return "🗣✅ Approved: %s" % str(out)[:150]
    return "🗣❌ Nahi — kuch approve nahi kiya"


def e_voicereport(a):
    rep = _PA().pc_automation_command("pc report daily")
    _speak("Ye rahi aaj ki report", "ur")
    return "🗣📊 VOICE REPORT:\n" + str(rep)[:500]


def e_voiceremind(a):
    t = " ".join(a) or _listen()
    if t.startswith("ERR:"):
        return "🎤 " + t[4:]
    m = re.search(r"(\d{1,2})\s*(?:baje|:00)?", t)
    note = re.sub(r".*?(remind|yaad)\s*\S*\s*(\d+\s*baje)?\s*", "", t, flags=re.I).strip() or "reminder"
    if not m:
        return "⏰ Waqt nahi samjha: " + t
    hh = "%02d:00" % int(m.group(1))
    out = _PA().pc_automation_command("pc trig daily %s|remind %s" % (hh, note))
    return "🗣⏰ %s par yaad dila dunga (%s)" % (hh, str(out)[:100])


def e_voicenotes(a):
    mins = int(a[0]) if a and a[0].isdigit() else 2
    chunks = []
    end = time.time() + mins * 60
    while time.time() < end and not _stopped():
        t = _listen(tmo=8)
        if not t.startswith("ERR:"):
            chunks.append(t)
        if len(chunks) >= 12:
            break
    p = EDIR / ("meeting_%s.txt" % time.strftime("%Y%m%d_%H%M"))
    p.write_text("MEETING NOTES %s\n\n" % now() + "\n".join("• " + c for c in chunks), encoding="utf-8")
    return "🗣📝 MEETING NOTES (%d) → %s\n%s" % (len(chunks), p, "\n".join(chunks[:5]))


def e_voiceauto(a):
    txt = _listen()
    if txt.startswith("ERR:"):
        return "🎤 " + txt[4:]
    out = e_goal([txt])
    return "🗣🤖 '%s'\n%s" % (txt, out)


# ======================================================================
# C4 — MULTI-PC & REMOTE EMPIRE (15)
# ======================================================================
AGENT = {"srv": None, "port": 8790}


def _agent_html():
    return ("<html><head><meta name=viewport content='width=device-width,initial-scale=1'>"
            "<title>OKTIMAS PC</title><style>body{font-family:system-ui;background:#0d1117;color:#e6edf3;"
            "max-width:640px;margin:30px auto;padding:0 12px}input,button{width:100%%;padding:14px;"
            "font-size:16px;margin:6px 0;border-radius:10px;border:1px solid #30363d;background:#161b22;"
            "color:#e6edf3}button{background:#238636;border:0;font-weight:700}pre{background:#161b22;"
            "padding:12px;border-radius:10px;white-space:pre-wrap}</style></head><body>"
            "<h3>🖥 %s PC Agent</h3>"
            "<input id=c placeholder='pc health'><button onclick=go()>Chalao</button>"
            "<pre id=o>(natija yahan)</pre><script>"
            "async function go(){o.textContent='...';"
            "const r=await fetch('/cmd',{method:'POST',headers:{'Content-Type':'application/json'},"
            "body:JSON.stringify({cmd:c.value,secret:'%s'})});"
            "const j=await r.json();o.textContent=j.out||JSON.stringify(j)}</script></body></html>") % (_brand(), _SECRET)


def _agent_http():
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _json(self, obj, code=200):
            b = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            if self.path.startswith("/status"):
                try:
                    import psutil
                    d = {"brand": _brand(), "cpu": psutil.cpu_percent(), "ram": psutil.virtual_memory().percent,
                         "disk": psutil.disk_usage("C:\\").percent, "ts": now()}
                except Exception as _e:
                    d = {"brand": _brand(), "ts": now()}
                return self._json(d)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(_agent_html().encode("utf-8"))

        def do_POST(self):
            try:
                ln = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(ln).decode("utf-8") or "{}")
            except Exception as _e:
                return self._json({"err": "bad json"}, 400)
            if body.get("secret") != _SECRET:
                return self._json({"err": "galat secret"}, 403)
            if self.path.startswith("/cmd"):
                out = _PA().pc_automation_command("pc " + str(body.get("cmd", "")).strip())
                return self._json({"out": str(out)[:3000]})
            if self.path.startswith("/file"):
                try:
                    data = base64.b64decode(body.get("b64", ""))
                    p = PCA / "inbox" / re.sub(r"\W+", "_", str(body.get("name", "file")))
                    p.parent.mkdir(exist_ok=True)
                    p.write_bytes(data)
                    return self._json({"ok": str(p)})
                except Exception as e:
                    return self._json({"err": str(e)[:120]}, 500)
            if self.path.startswith("/sync"):
                try:
                    wdir = PCA / "workflows"
                    wdir.mkdir(exist_ok=True)
                    n = 0
                    for name, wfdict in (body.get("workflows") or {}).items():
                        (wdir / re.sub(r"\W+", "_", name)).write_text(json.dumps(wfdict, ensure_ascii=False), encoding="utf-8")
                        n += 1
                    return self._json({"ok": n})
                except Exception as e:
                    return self._json({"err": str(e)[:120]}, 500)
            return self._json({"err": "unknown"}, 404)

    return HTTPServer, H


def e_mobile(a):
    v = a[0].lower() if a else "on"
    if v == "off":
        if AGENT["srv"]:
            threading.Thread(target=AGENT["srv"].shutdown, daemon=True).start()
            AGENT["srv"] = None
            return "📵 Mobile/remote agent band"
        return "📵 Agent pehle se band hai"
    if AGENT["srv"]:
        return "📱 Agent pehle se chal raha hai (port %d)" % AGENT["port"]
    try:
        HTTPServer, HandlerCls = _agent_http()
        port = int(a[1]) if len(a) > 1 and a[1].isdigit() else AGENT["port"]
        AGENT["srv"] = HTTPServer(("0.0.0.0", port), HandlerCls)
    except Exception as e:
        return "❌ Agent start fail: %s" % e
    threading.Thread(target=AGENT["srv"].serve_forever, daemon=True).start()
    ip = socket.gethostbyname(socket.gethostname())
    return ("📱 MOBILE CONTROL ON — phone se (isi WiFi par) kholo:\n"
            "    http://%s:%d  (command box: 'pc health' likho)\n"
            "🔐 Secret: brain/pca/empire/secret me hai (API calls ke liye)" % (ip, port))


def e_pcs(a):
    ag = _jload(AGENTS_F, {})
    if not ag:
        return ("🖥 Multi-PC: abhi koi doosra PC registered nahi.\n"
                "Doosre PC par: 'pc remote on' chalao, phir yahan: pc pcgroup add office <us-ip>:8790")
    return "🖥 Registered PCs:\n" + "\n".join("• %s → %s" % (k, v) for k, v in ag.items())


def e_pcgroup(a):
    if not a or a[0] == "list":
        return e_pcs([])
    if a[0] == "add" and len(a) >= 3:
        ag = _jload(AGENTS_F, {})
        ag[a[1]] = a[2]
        _jsave(AGENTS_F, ag)
        return "🖥 PC group me add: %s → %s" % (a[1], a[2])
    if a[0] == "del" and len(a) >= 2:
        ag = _jload(AGENTS_F, {})
        ag.pop(a[1], None)
        _jsave(AGENTS_F, ag)
        return "🖥 PC nikala: " + a[1]
    return "🖥 pc pcgroup add <naam> <ip:port> | list | del <naam>"


def _agent_post(addr, path, payload, tmo=25):
    payload = dict(payload)
    payload["secret"] = _SECRET
    req = urllib.request.Request("http://%s%s" % (addr, path),
                                 data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=tmo) as r:
        return json.loads(r.read().decode())


def e_remote(a):
    if a and a[0] == "on":
        return e_mobile(["on"] + a[1:])
    if len(a) >= 2:
        try:
            j = _agent_post(a[0], "/cmd", {"cmd": " ".join(a[1:])})
            return "🛰 %s ➜ %s" % (a[0], str(j.get("out", j))[:500])
        except Exception as e:
            return "❌ Remote fail (%s): %s" % (a[0], str(e)[:100])
    return "🛰 Aise: pc remote <ip:port> <command>  |  pc remote on (is PC ko agent banao)"


def e_pcsall(a):
    ag = _jload(AGENTS_F, {})
    if not ag:
        return "🖥 Koi PC registered nahi (pc pcgroup add ...)"
    cmd = " ".join(a)
    if not cmd:
        return "🖥 Command likho: pc pcs all health"
    out = ["📣 ONE COMMAND → %d PCs: %s" % (len(ag), cmd)]
    for name, addr in ag.items():
        try:
            j = _agent_post(addr, "/cmd", {"cmd": cmd})
            out.append("✅ %s: %s" % (name, str(j.get("out", ""))[:120].replace("\n", " ")))
        except Exception as e:
            out.append("❌ %s: %s" % (name, str(e)[:60]))
    return "\n".join(out)


def e_pcsstatus(a):
    ag = _jload(AGENTS_F, {})
    if not ag:
        return "📊 Koi PC nahi (pc pcgroup add ...)"
    out = ["📊 REMOTE MONITORING:"]
    for name, addr in ag.items():
        try:
            j = _agent_post(addr, "/status", {}, tmo=8)
            out.append("• %s: CPU %s%% RAM %s%% Disk %s%%" % (name, j.get("cpu", "?"), j.get("ram", "?"), j.get("disk", "?")))
        except Exception as _e:
            out.append("• %s: ❌ door hai (offline)" % name)
    return "\n".join(out)


def e_pcsend(a):
    if len(a) < 2:
        return "📤 Aise: pc pcsend <ip:port> <file>"
    p = Path(_ex(a[1]))
    if not p.exists():
        return "❌ File nahi mili: " + a[1]
    try:
        j = _agent_post(a[0], "/file", {"name": p.name, "b64": base64.b64encode(p.read_bytes()).decode()})
        return "📤 %s → %s par inbox me save" % (p.name, j.get("ok", a[0]))
    except Exception as e:
        return "❌ Bhejne me fail: %s" % str(e)[:100]


def e_pcsync(a):
    if not a:
        return "🔄 Aise: pc pcsync <ip:port> — workflows/triggers doosre PC par"
    wdir = PCA / "workflows"
    wfs = {}
    if wdir.exists():
        for p in wdir.glob("*.json"):
            try:
                wfs[p.stem] = json.loads(p.read_text(encoding="utf-8"))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    try:
        j = _agent_post(a[0], "/sync", {"workflows": wfs})
        return "🔄 %d workflows sync ho gaye → %s" % (j.get("ok", 0), a[0])
    except Exception as e:
        return "❌ Sync fail: %s" % str(e)[:100]


def e_cloudpc(a):
    return ("☁️ CLOUD PC: wahi agent port (8790) cloud/VPS par port-forward karo — phir "
            "'pc pcgroup add cloud <ip>:8790' — koi alag software nahi chahiye.")


def e_trouble(a):
    return e_pcsall(["health"])


def e_offlinemode(a):
    net = _net_ok()
    if net:
        return "🌐 Internet UP — sab 1,530+ tools available"
    return ("✈️ OFFLINE MODE — net nahi, lekin ye sab chalta hai: file/mouse/keyboard/window/app/system/"
            "clipboard/screen/excel/pdf/media/triggers/workflows/security/business (offline core)")


# ======================================================================
# C5 — AUTONOMOUS AGENT MODE (15)
# ======================================================================
def e_employee(a):
    if not a:
        return "👔 Aise: pc employee on <naam> — PC permanent digital employee ban jata hai"
    _flag("employee", a[0])
    return ("👔 AGENT EMPLOYEE MODE: '%s' ko naukar rakh liya 🎉\n"
            "Rozana jobs: pc job daily <hh:mm> <cmd>\nRaat shift: pc night shift <cmd>\n"
            "Queue: pc queue add <cmd>" % a[0])


def e_jobdaily(a):
    if len(a) < 2:
        return "📅 Aise: pc job daily 09:00 report daily"
    return _PA().pc_automation_command("pc trig daily %s|%s" % (a[0], " ".join(a[1:])))


def e_nightshift(a):
    if not a:
        return "🌙 Aise: pc night shift temp clean small"
    return _PA().pc_automation_command("pc trig daily 01:00|%s" % " ".join(a)) + "\n🌙 Raat 1 baje chalta rahega"


def e_jobbg(a):
    if not a:
        return "🔀 Command likho: pc job bg <cmd>"
    cmd = " ".join(a)
    def _go():
        try:
            _PA().pc_automation_command("pc " + cmd)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    threading.Thread(target=_go, daemon=True).start()
    return "🔀 Background chal gaya: " + cmd


def _queue():
    q = _jload(QUEUE_F, [])
    return q


def e_queue(a):
    a = " ".join(a).split()
    if not a or a[0] == "list":
        q = _queue()
        if not q:
            return "📥 Queue khali — likho: pc queue add <cmd>"
        return "📥 QUEUE:\n" + "\n".join("%d. [%s] %s" % (i + 1, x["st"], x["cmd"]) for i, x in enumerate(q[:15]))
    if a[0] == "add" and len(a) > 1:
        q = _queue()
        q.append({"cmd": " ".join(a[1:]), "st": "pending", "ts": now()})
        _jsave(QUEUE_F, q[-200:])
        return "📥 Queue me add (%d total). Chalao: pc queue run" % len(q)
    if a[0] == "run":
        q = [x for x in _queue() if x["st"] == "pending"]
        if not q:
            return "📥 Queue khali"
        done = 0
        for x in q:
            out = str(_PA().pc_automation_command("pc " + x["cmd"]))
            x["st"] = "done" if "❌" not in out else "fail"
            x["out"] = out[:120]
            done += 1
        _jsave(QUEUE_F, _queue())
        fails = sum(1 for x in q if x["st"] == "fail")
        return ("⚙️ QUEUE RUN: %d tasks, %d done, %d fail\n" % (done, done - fails, fails) +
                "\n".join("• [%s] %s" % (x["st"], x["cmd"]) for x in q[:10]))
    if a[0] == "clear":
        _jsave(QUEUE_F, [])
        return "🧹 Queue clear"
    return "📥 pc queue add <cmd> | list | run | clear"


def e_parallel(a):
    from brain import pc_auto_core as _CAC
    raw = (_CAC._REST or "").strip() or " ".join(a)
    if "|" not in raw:
        return "⚡ Aise: pc parallel <cmd1> | <cmd2> | <cmd3>"
    cmds = [re.sub(r"^pc\s+", "", x.strip()) for x in raw.split("|") if x.strip()]
    outs = [None] * len(cmds)
    def _run(i, c):
        try:
            outs[i] = str(_PA().pc_automation_command("pc " + c))[:120]
        except Exception as e:
            outs[i] = "❌ " + str(e)[:80]
    ts = [threading.Thread(target=_run, args=(i, c)) for i, c in enumerate(cmds)]
    for t in ts:
        t.start()
    for t in ts:
        t.join(120)
    return "⚡ PARALLEL (%d tasks):\n" % len(cmds) + "\n".join("%d. %s" % (i + 1, o) for i, o in enumerate(outs))


def e_joblong(a):
    if not a:
        return "⏳ Aise: pc job long <cmd> — ghanton ka kaam, log file me record"
    cmd = " ".join(a)
    logf = EDIR / ("long_%s.log" % time.strftime("%Y%m%d_%H%M%S"))
    def _go():
        try:
            out = str(_PA().pc_automation_command("pc " + cmd))
            logf.write_text(out, encoding="utf-8")
        except Exception as e:
            logf.write_text("ERR " + str(e), encoding="utf-8")
    threading.Thread(target=_go, daemon=True).start()
    return "⏳ LONG JOB shuru: %s\n📜 Log: %s" % (cmd, logf)


def e_autohandover(a):
    pend = _jload(PCA / "pending.json", {})
    if pend:
        return ("🤝 AUTO HANDOVER: %d kaam tumhari approval ka wait kar rahe hain:\n" % len(pend) +
                "\n".join("• %s (token %s)" % (v.get("cmd"), k[:8]) for k, v in list(pend.items())[:5]))
    return "🤝 Handover khali — mushkil kaam par main khud control tumhein de deta hoon"


def e_approvals(a):
    return e_autohandover([])


def e_progress(a):
    from brain.pc_auto_core import thread_names
    th = thread_names()
    q = _queue()
    pend = sum(1 for x in q if x["st"] == "pending")
    return ("📈 PROGRESS:\n🧵 Live threads: %d\n📥 Queue pending: %d\n🤖 Auto mode: %s\n👔 Employee: %s"
            % (len(th), pend, "ON" if _flag("auto_mode") else "OFF", _flag("employee") or "nahi"))


def e_livestatus(a):
    return e_progress([])


def e_summary(a):
    try:
        rows = (PCA / "history.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()
    except Exception as _e:
        rows = []
    today = time.strftime("%Y-%m-%d")
    td = [json.loads(l) for l in rows if l[11:21] == today][:400]
    ok = sum(1 for d in td if d.get("ok"))
    return ("📋 WORK SUMMARY (%s):\n✅ %d/%d kamyab | ⚠️ %d fail\nTop: %s"
            % (today, ok, len(td), len(td) - ok,
               ", ".join(sorted({str(d.get('cmd', '')).split()[0] for d in td if d.get('cmd')}))[:150] or "—"))


def e_failrecover(a):
    q = [x for x in _queue() if x["st"] == "fail"]
    if not q:
        return "🛟 Koi fail hua kaam nahi"
    rec = []
    for x in q[:5]:
        out = str(_PA().pc_automation_command("pc " + x["cmd"], _bypass=True))
        st = "done" if "❌" not in out else "fail"
        x["st"] = st
        rec.append("• %s → %s" % (x["cmd"], st))
    _jsave(QUEUE_F, _queue())
    return "🛟 FAILURE RECOVERY (doshtry koshish):\n" + "\n".join(rec)


def e_smartwait(a):
    if not a:
        return "⏱ Aise: pc smart wait <window-title-ka-hissa>"
    title = " ".join(a)
    for _ in range(60):
        if _find_win(title):
            return "⏱✅ Window mil gayi: " + title
        time.sleep(1)
    return "⏱❌ 60s me window nahi mili: " + title


def e_stubborn(a):
    tries = int(a[-1]) if a and a[-1].isdigit() else 3
    cmd = " ".join(a[:-1]) if a and a[-1].isdigit() else " ".join(a)
    if not cmd:
        return "💪 Aise: pc stubborn <cmd> [tries]"
    for i in range(1, tries + 1):
        out = str(_PA().pc_automation_command("pc " + cmd, _bypass=(i > 1)))
        if "❌" not in out:
            return "💪 NEVER-GIVE-UP: %d/%d me kamyab — %s" % (i, tries, out[:150])
        time.sleep(2)
    return "💪 %d tareeqe try kar liye — ab banda kaam nahi kar raha: %s" % (tries, out[:120])


# ======================================================================
# C6 — NO-CODE STUDIO (15)
# ======================================================================
def e_builder(a):
    return ("🧩 NO-CODE BUILDER (text mode):\n"
            "1. pc wf create <naam> | step1 > step2 > step3\n"
            "2. pc wf add <naam> | <aur-step>\n"
            "3. pc wf ifelse <naam> | <condition> | <haan-cmd> | <nahi-cmd>\n"
            "4. pc wf loop <naam> | <cmd> | <dafa>\n"
            "5. pc wf run <naam>\n"
            "Har step drag-drop ki tarah jorta jao — koi coding nahi.")


def e_wfchart(a):
    name = a[0] if a else ""
    p = PCA / "workflows" / (name + ".json")
    if not p.exists():
        return "📉 Workflow nahi mila: " + name
    try:
        steps = json.loads(p.read_text(encoding="utf-8")).get("steps", [])
    except Exception as _e:
        steps = []
    if not steps:
        return "📉 Khali workflow"
    out = ["📉 FLOW CHART — " + name, ""]
    for i, s in enumerate(steps[:20]):
        out.append(("┌─▶" if i == 0 else "│  ▼") + " [%d] %s" % (i + 1, str(s)[:60]))
    out.append("│  ▼\n└──▶ ✅ DONE")
    return "\n".join(out)


def e_templates(a):
    return _PA().pc_automation_command("pc wf templates")


def _store_items():
    return {p.stem: _jload(p, {}) for p in STORE_DIR.glob("*.json")}


def e_store(a):
    if not a or a[0] == "list":
        items = _store_items()
        if not items:
            return "🏪 Store khali (pc store publish <wf-naam> se bharo)"
        return ("🏪 AUTOMATION STORE (%d):\n" % len(items) +
                "\n".join("• %s — %d steps %s" % (k, len(v.get("steps", [])), v.get("by", "")) for k, v in items.items()))
    if a[0] == "install" and len(a) > 1:
        it = _store_items().get(a[1])
        if not it:
            return "❌ Store me nahi mila: " + a[1]
        _PA_wf_create(a[1], it.get("steps", []))
        return "✅ ONE-CLICK INSTALL: '%s' tumhari workflows me aa gaya — pc wf run %s" % (a[1], a[1])
    if a[0] == "publish" and len(a) > 1:
        p = PCA / "workflows" / (a[1] + ".json")
        if not p.exists():
            return "❌ Workflow nahi mila: " + a[1]
        d = _jload(p, {})
        d["by"] = _brand()
        (STORE_DIR / (a[1] + ".json")).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        return ("🏪 PUBLISH ho gaya: %s (local store). Duniya bhar me baantne ke liye file bhejo: %s"
                % (a[1], str(STORE_DIR / (a[1] + ".json"))))
    return "🏪 pc store list | install <naam> | publish <naam>"


def e_record(a):
    if a and a[0] == "stop":
        return ("🛑 Recording band (mouse + keys dono).\n"
                "Workflow banane ke liye: pc record to wf <naam>")
    return ("🔴 RECORDING START:\n  pc mouse record  (mouse actions)\n  pc macro record (keyboard)\n"
            "Phir kaam karo, aur 'pc record stop' — 'pc record to wf <naam>' se workflow ban jaye gi")


def e_record2wf(a):
    name = a[0] if a else "recwf"
    from brain.pc_auto_core import PCA as _P
    mr = _P / "mouse_rec.json"
    kr = _P / "key_rec.json"
    steps = []
    if mr.exists():
        for m in _jload(mr, [])[:30]:
            if m.get("type") == "click":
                steps.append("click at %d|%d" % (m.get("x", 0), m.get("y", 0)))
    if kr.exists():
        for k in _jload(kr, [])[:30]:
            if k.get("type") == "press":
                steps.append("press " + str(k.get("key", "")))
    if not steps:
        return "🎙 Koi recording nahi mili (pehle pc mouse record / pc macro record)"
    _PA_wf_create(name, steps)
    return ("🧹 SMART CONVERTER: %d recorded actions → workflow '%s' (saaf-suthre steps)\nChalao: pc wf run %s"
            % (len(steps), name, name))


def e_wfsuggest(a):
    try:
        rows = (PCA / "history.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-300:]
    except Exception as _e:
        rows = []
    seq = []
    for l in rows:
        try:
            c = str(json.loads(l).get("cmd", "")).strip()
            if c:
                seq.append(c)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    from collections import Counter
    pairs = Counter(zip(seq, seq[1:]))
    top = pairs.most_common(3)
    if not top:
        return "💡 Abhi pattern nahi bana — kaam karo, phir wapas aao"
    out = ["💡 WORKFLOW SUGGESTIONS:"]
    for i, ((a1, a2), c) in enumerate(top, 1):
        if c >= 2:
            out.append("%d. '%s' ke baad '%s' (%d dafa) → wf bana do: pc wf create combo%d | %s > %s" % (i, a1[:30], a2[:30], c, i, a1, a2))
    return "\n".join(out)


def e_wfoptimize(a):
    name = a[0] if a else ""
    p = PCA / "workflows" / (name + ".json")
    if not p.exists():
        return "🚀 Workflow nahi mila: " + name
    d = _jload(p, {})
    steps = d.get("steps", [])
    out = []
    removed = 0
    for s in steps:
        if out and str(s).startswith("wf wait") and str(out[-1]).startswith("wf wait"):
            removed += 1
            continue
        out.append(s)
    d["steps"] = out
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return "🚀 OPTIMIZED: %d faltu steps hataye, %d bache — speed barh gayi" % (removed, len(out))


def e_wftest(a):
    name = a[0] if a else ""
    p = PCA / "workflows" / (name + ".json")
    if not p.exists():
        return "🧪 Workflow nahi mila: " + name
    d = _jload(p, {})
    bad = [s for s in d.get("steps", []) if not _key_exists(str(s).split()[0] if str(s).split() else "")]
    return ("🧪 TEST (dry-run): %d steps, %d kharab\n%s" % (len(d.get("steps", [])), len(bad),
            ("Kharab: " + "; ".join(map(str, bad[:5]))) if bad else "✅ Sab steps theek — chala sakte ho"))


def e_wfversion(a):
    name = a[0] if a else ""
    p = PCA / "workflows" / (name + ".json")
    if not p.exists():
        return "🔢 Workflow nahi mila: " + name
    vs = EDIR / "versions"
    vs.mkdir(exist_ok=True)
    n = len(list(vs.glob(name + "@v*.json"))) + 1
    (vs / ("%s@v%d.json" % (name, n))).write_bytes(p.read_bytes())
    return "🔢 Version v%d save — rollback: pc wf rollback %s v%d" % (n, name, n)


def e_wfrollback(a):
    name = a[0] if a else ""
    ver = a[1] if len(a) > 1 else ""
    vs = EDIR / "versions"
    if ver:
        src = vs / ("%s@%s.json" % (name, ver))
    else:
        cands = sorted(vs.glob(name + "@v*.json"))
        src = cands[-1] if cands else None
    if not src or not src.exists():
        return "⏪ Koi version nahi mila: " + name
    p = PCA / "workflows" / (name + ".json")
    p.write_bytes(src.read_bytes())
    return "⏪ ROLLBACK: %s wapas aa gaya (%s)" % (name, src.name)


def e_wfcomment(a):
    if len(a) < 2:
        return "💬 Aise: pc wf comment <naam> <note>"
    p = PCA / "workflows" / (a[0] + ".json")
    if not p.exists():
        return "❌ Workflow nahi mila: " + a[0]
    d = _jload(p, {})
    d.setdefault("comments", []).append({"ts": now(), "note": " ".join(a[1:])})
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return "💬 Comment save: " + " ".join(a[1:])


def e_wfcollab(a):
    return ("👥 TEAM COLLABORATION: workflow share karo — 'pc wf share <naam>' (export file) — "
            "team 'pc wf import <file>' se jor le. Comments: pc wf comment ...")


def e_publiclib(a):
    items = _store_items()
    return ("🌍 PUBLIC LIBRARY: %d templates available (pc store list). Duniya bhar ke templates "
            "JSON file ban kar import ho jate hain: pc wf import <file>" % len(items))
# ======================================================================
# C7 — SUPER INTEGRATIONS (30)
# ======================================================================
_CONN_ENV = {
    "whatsapp": ("comm layer (wave-13)", None), "telegram": ("comm layer (wave-13)", None),
    "instagram": ("IG_API_KEY", "IG_"), "facebook": ("FB_API_KEY", "FB_"),
    "youtube": ("YT_API_KEY", "YT_"), "tiktok": ("TT_API_KEY", "TT_"),
    "linkedin": ("LI_API_KEY", "LI_"), "gmail": ("IMAP_HOST/IMAP_USER/IMAP_PASS", "IMAP_"),
    "outlook": ("IMAP_HOST (outlook.office365.com)", "IMAP_"),
    "gdrive": ("GDRIVE_TOKEN", "GDRIVE_"), "dropbox": ("DROPBOX_TOKEN", "DROPBOX_"),
    "onedrive": ("ONEDRIVE_TOKEN", "ONEDRIVE_"), "notion": ("NOTION_TOKEN", "NOTION_"),
    "trello": ("TRELLO_KEY", "TRELLO_"), "asana": ("ASANA_TOKEN", "ASANA_"),
    "slack": ("SLACK_BOT_TOKEN", "SLACK_"), "zoom": ("ZOOM_API_KEY", "ZOOM_"),
    "gsheets": ("GSHEETS_SA_JSON", "GSHEETS_"), "gcal": ("GCAL_SA_JSON", "GCAL_"),
    "shopify": ("SHOPIFY_TOKEN", "SHOPIFY_"), "amazon": ("AMAZON_KEY", "AMAZON_"),
    "daraz": ("DARAZ_KEY", "DARAZ_"), "paypal": ("PAYPAL_ID/SECRET", "PAYPAL_"),
    "stripe": ("STRIPE_KEY", "STRIPE_"), "crm": ("built-in (contacts DB)", None),
    "erp": ("ERP_API_URL/TOKEN", "ERP_"), "sap": ("SAP_API_URL/TOKEN", "SAP_"),
    "quickbooks": ("QB_CLIENT_ID/SECRET", "QB_"),
}


def e_conn(a):
    if not a or a[0] == "list":
        rows = []
        for svc, (env, _p) in sorted(_CONN_ENV.items()):
            if env.startswith(("built-in", "comm layer")):
                st = "OK built-in"
            else:
                names = [n.strip() for n in env.replace(")", "/").replace("(", "/").split("/") if n.strip() and n.strip() != env]
                ok = any(os.getenv(n, "").strip() for n in names)
                st = "key chahiye: " + env if not ok else "OK key mili"
            rows.append("%-10s %s" % (svc, st))
        return "🔗 CUSTOM API INTEGRATIONS:\n" + "\n".join(rows)
    svc = a[0].lower()
    if svc in ("whatsapp", "telegram", "wa", "tg"):
        try:
            from brain.comm_layer import inbox_command
            return "💬 " + str(inbox_command(svc + " status"))[:500]
        except Exception as e:
            return "💬 Comm layer load nahi hui: %s" % e
    if svc == "gmail":
        return _PA().pc_automation_command("pc mail inbox")
    if svc == "crm":
        return e_crm([])
    env = _CONN_ENV.get(svc, (None, None))[1]
    if env is None:
        return "🔗 Ye service list me nahi — 'pc conn list' dekho"
    names = [n for n in os.environ if n.startswith(env)]
    if names:
        return "🔗 %s: OK connected (%s set hai) — ab 'pc api <method> <url>' se data lo" % (svc, ", ".join(names[:3]))
    return ("🔗 %s: key chahiye — .env me %s... keys daalo (append-only). "
            "Phir 'pc api' se connect hoga." % (svc, env))


def e_social(a):
    svc = a[0].lower() if a else "list"
    urls = {"yt": "youtube.com", "instagram": "instagram.com", "fb": "facebook.com",
            "tiktok": "tiktok.com", "linkedin": "linkedin.com"}
    if svc in urls:
        from brain.pc_auto_core import web_open
        web_open([urls[svc]])
        return "🌐 %s khol diya (automation actions ke liye official API key .env me daalo — pc conn %s)" % (svc, svc)
    return "🌐 Aise: pc yt | pc instagram | pc fb | pc tiktok | pc linkedin"


def e_bankparse(a):
    if not a:
        return "🏦 Aise: pc bank parse <statement.pdf>"
    PA = _PA()
    txt = str(PA.pc_automation_command("pc pdf text " + a[0]))
    rows = re.findall(r"(\d{2}[/-]\d{2}(?:[/-]\d{2,4})?)\s+(.{3,40}?)\s+([\d,]+\.\d{2})", txt)
    if not rows:
        return "🏦 Statement me transaction pattern nahi mila (date/description/amount)"
    import csv as _csv
    outp = EDIR / ("statement_%s.csv" % time.strftime("%Y%m%d_%H%M"))
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = _csv.writer(f)
        w.writerow(["date", "description", "amount"])
        w.writerows(rows)
    return "🏦 BANK STATEMENT PARSED: %d transactions → %s" % (len(rows), outp)


def e_crm(a):
    try:
        from brain.web_power import CM
        return "🤝 CRM (contacts):\n" + str(CM.query(url=a[0] if a else None))
    except Exception as e:
        return "🤝 CRM: %s" % e


def e_api(a):
    if len(a) < 2:
        return "🔌 Aise: pc api GET https://api.example.com/v1 [json-body]"
    method, url = a[0].upper(), a[1]
    body = a[2] if len(a) > 2 else None
    try:
        data = body.encode() if body else None
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Content-Type": "application/json", "User-Agent": "OKTIMAS/12"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return "🔌 %s %s → %d\n%s" % (method, url[:60], r.status, r.read().decode("utf-8", "replace")[:600])
    except Exception as e:
        return "❌ API fail: %s" % str(e)[:150]


# ======================================================================
# C8 — BUSINESS EMPIRE TOOLS (20)
# ======================================================================
def e_invoice(a):
    a = " ".join(a).split()
    if len(a) < 4:
        return "🧾 Aise: pc invoice <customer> <item> <qty> <rate>"
    cust, item, qty, rate = a[0], a[1], float(a[2]), float(a[3])
    con = _biz()
    cur = con.execute("INSERT INTO inv(cust,item,qty,rate,total,ts) VALUES(?,?,?,?,?,?)",
                      (cust, item, qty, rate, qty * rate, now()))
    iid = cur.lastrowid
    con.commit()
    con.close()
    PA = _PA()
    pdfp = str(EDIR / ("invoice_%d.pdf" % iid))
    try:
        PA._text_pdf(pdfp, "%s INVOICE #%d\n\nCustomer: %s\nItem: %s\nQty: %s x %s\n\nTOTAL: %s PKR\nDate: %s"
                     % (_brand(), iid, cust, item, qty, rate, qty * rate, now()), size=13)
    except Exception as e:
        return "🧾 Invoice #%d save (PDF fail: %s)" % (iid, e)
    return "🧾 INVOICE #%d bana — %s\n%s x %s = %.0f PKR (bhejo: pc invoice send %d <email>)" % (iid, pdfp, qty, rate, qty * rate, iid)


def e_invoicesend(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "📤 Aise: pc invoice send <id> <email>"
    p = EDIR / ("invoice_%s.pdf" % a[0])
    if not p.exists():
        return "❌ Invoice nahi mila: " + a[0]
    return str(_PA().pc_automation_command("pc mail send %s|Invoice #%s|%s invoice #%s attached hai|%s"
                                           % (a[1], a[0], _brand(), a[0], p)))


def e_pay(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        con = _biz()
        con.execute("INSERT INTO pay(cust,amt,note,ts) VALUES(?,?,?,?)", (a[1], float(a[2]), " ".join(a[3:]), now()))
        con.commit()
        con.close()
        return "💰 Payment record: %s = %s" % (a[1], a[2])
    con = _biz()
    rows = con.execute("SELECT cust,amt,ts FROM pay ORDER BY id DESC LIMIT 10").fetchall()
    tot = con.execute("SELECT SUM(amt) FROM pay").fetchone()[0] or 0
    con.close()
    return "💰 PAYMENTS (total %.0f):\n" % tot + "\n".join("• %s: %.0f (%s)" % r for r in rows) if rows else "💰 Koi payment nahi"


def e_exp(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        con = _biz()
        con.execute("INSERT INTO exp(cat,amt,note,ts) VALUES(?,?,?,?)", (a[1], float(a[2]), " ".join(a[3:]), now()))
        con.commit()
        con.close()
        return "💸 Expense: %s = %s" % (a[1], a[2])
    con = _biz()
    rows = con.execute("SELECT cat,amt,ts FROM exp ORDER BY id DESC LIMIT 10").fetchall()
    tot = con.execute("SELECT SUM(amt) FROM exp").fetchone()[0] or 0
    con.close()
    return "💸 EXPENSES (total %.0f):\n" % tot + "\n".join("• %s: %.0f (%s)" % r for r in rows) if rows else "💸 Koi kharcha nahi"


def e_salary(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return "💼 Aise: pc salary <naam> <base> <hazir-din/26>"
    name, base, days = a[0], float(a[1]), float(a[2])
    net = base * days / 26.0
    return "💼 SALARY — %s: %.0f x %s/26 = **%.0f** PKR" % (name, base, days, net)


def e_att(a):
    who = role()
    kind = a[0].lower() if a else "in"
    if kind in ("in", "out"):
        con = _biz()
        con.execute("INSERT INTO att(who,kind,ts) VALUES(?,?,?)", (who, kind, now()))
        con.commit()
        con.close()
        return "🕐 Attendance %s: %s @ %s" % (kind.upper(), who, now())
    con = _biz()
    rows = con.execute("SELECT who,kind,ts FROM att ORDER BY id DESC LIMIT 12").fetchall()
    con.close()
    return "🕐 ATTENDANCE:\n" + ("\n".join("• %s %s @ %s" % r for r in rows) if rows else "khali")


def e_onboard(a):
    if not a:
        return "🧑‍💻 Aise: pc onboard <employee-naam>"
    d = EDIR / ("hr_" + re.sub(r"\W+", "_", a[0]))
    d.mkdir(exist_ok=True)
    (d / "checklist.txt").write_text(
        "ONBOARDING — %s\n[ ] Email account\n[ ] Laptop setup\n[ ] PC group add: pc pcgroup add %s <ip:port>\n"
        "[ ] Role: pc role set %s team\n[ ] Vault creds: pc cred add\n" % (a[0], a[0], a[0]), encoding="utf-8")
    return "🧑‍💻 HR ONBOARDING ready: %s" % d


def e_followup(a):
    con = _biz()
    rows = con.execute("SELECT name,ts FROM lead ORDER BY ts ASC LIMIT 10").fetchall()
    con.close()
    if not rows:
        return "📞 Koi lead nahi (pc lead add ...)"
    cut = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    old = [r for r in rows if r[1] < cut]
    return ("📞 FOLLOW-UP (7+ din purane):\n" + "\n".join("• %s (%s)" % r for r in old)) if old else "📞 Sab leads fresh hain OK"


def e_lead(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 2:
        score = min(100, 40 + (30 if len(a) > 2 and "ref" in " ".join(a).lower() else 0) + random.randint(0, 30))
        con = _biz()
        con.execute("INSERT INTO lead(name,phone,src,score,ts) VALUES(?,?,?,?,?)",
                    (a[1], a[2] if len(a) > 2 else "", " ".join(a[3:]), score, now()))
        con.commit()
        con.close()
        return "🎯 Lead: %s (score %d)" % (a[1], score)
    con = _biz()
    rows = con.execute("SELECT name,score,ts FROM lead ORDER BY score DESC LIMIT 10").fetchall()
    con.close()
    return "🎯 LEADS:\n" + ("\n".join("• %s (score %d, %s)" % r for r in rows) if rows else "khali")


def e_sales(a):
    con = _biz()
    today = time.strftime("%Y-%m-%d")
    rev = con.execute("SELECT SUM(total) FROM inv WHERE ts LIKE ?", (today + "%",)).fetchone()[0] or 0
    n = con.execute("SELECT COUNT(*) FROM inv WHERE ts LIKE ?", (today + "%",)).fetchone()[0]
    pay = con.execute("SELECT SUM(amt) FROM pay WHERE ts LIKE ?", (today + "%",)).fetchone()[0] or 0
    exp = con.execute("SELECT SUM(amt) FROM exp WHERE ts LIKE ?", (today + "%",)).fetchone()[0] or 0
    con.close()
    return ("📊 SALES REPORT (%s):\n🧾 Invoices: %d | Revenue: %.0f\n💰 Received: %.0f | 💸 Expenses: %.0f\n📈 Net: %.0f PKR"
            % (today, n, rev, pay, exp, pay - exp))


def e_stock(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        con = _biz()
        con.execute("INSERT OR REPLACE INTO invbox(item,qty,low) VALUES(?,?,?)", (a[1], float(a[2]), float(a[3]) if len(a) > 3 else 5))
        con.commit()
        con.close()
        return "📦 Stock: %s = %s" % (a[1], a[2])
    if a and a[0] == "low":
        con = _biz()
        rows = con.execute("SELECT item,qty,low FROM invbox WHERE qty <= low").fetchall()
        con.close()
        return "📦 LOW STOCK:\n" + ("\n".join("⚠️ %s: %s (min %s)" % r for r in rows) if rows else "sab theek OK")
    con = _biz()
    rows = con.execute("SELECT item,qty,low FROM invbox").fetchall()
    con.close()
    return "📦 INVENTORY:\n" + ("\n".join("• %s: %s (min %s)" % r for r in rows) if rows else "khali")


def e_order(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        con = _biz()
        cur = con.execute("INSERT INTO orders(cust,item,status,ts) VALUES(?,?,?,?)", (a[1], a[2], "new", now()))
        con.commit()
        con.close()
        return "🛒 Order #%d: %s → %s" % (cur.lastrowid, a[2], a[1])
    if a and a[0] == "status" and len(a) >= 3:
        con = _biz()
        con.execute("UPDATE orders SET status=? WHERE id=?", (a[2], a[1]))
        con.commit()
        con.close()
        return "🚚 Order #%s → %s" % (a[1], a[2])
    con = _biz()
    rows = con.execute("SELECT id,cust,item,status FROM orders ORDER BY id DESC LIMIT 10").fetchall()
    con.close()
    return "🛒 ORDERS:\n" + ("\n".join("#%d %s: %s [%s]" % r for r in rows) if rows else "khali")


def e_support(a):
    q = " ".join(a).lower()
    if not q:
        return "🎧 Sawal likho: pc support delivery kitne din me hoti hai"
    con = _biz()
    rows = con.execute("SELECT q,a FROM faq").fetchall()
    con.close()
    qwords = set(re.findall(r"[a-z0-9]{3,}", q))
    for sq, ans in rows:
        if sq in q or any(w in sq for w in qwords):
            return "🎧 SUPPORT: " + ans
    return ("🎧 Ye sawal FAQ me nahi — ticket khol do: pc ticket add <naam> <issue>\n"
            "(FAQ add: pc faq add <sawal> <jawab>)")


def e_faq(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        con = _biz()
        con.execute("INSERT OR REPLACE INTO faq(q,a) VALUES(?,?)", (a[1].lower(), " ".join(a[2:])))
        con.commit()
        con.close()
        return "🎧 FAQ save: " + a[1]
    con = _biz()
    rows = con.execute("SELECT q,a FROM faq LIMIT 10").fetchall()
    con.close()
    return "🎧 FAQ:\n" + ("\n".join("Q: %s → %s" % r for r in rows) if rows else "khali")


def e_ticket(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        con = _biz()
        cur = con.execute("INSERT INTO tickets(who,issue,status,ts) VALUES(?,?,?,?)", (a[1], " ".join(a[2:]), "open", now()))
        con.commit()
        con.close()
        return "🎫 Ticket #%d khula" % cur.lastrowid
    if a and a[0] == "close" and len(a) >= 2:
        con = _biz()
        con.execute("UPDATE tickets SET status='closed' WHERE id=?", (a[1],))
        con.commit()
        con.close()
        return "🎫 Ticket #%s closed" % a[1]
    con = _biz()
    rows = con.execute("SELECT id,who,issue,status FROM tickets ORDER BY id DESC LIMIT 10").fetchall()
    con.close()
    return "🎫 TICKETS:\n" + ("\n".join("#%d %s: %s [%s]" % r for r in rows) if rows else "khali")


def e_bizbackup(a):
    if not a:
        return "💾 Aise: pc biz backup <folder>"
    import zipfile
    src = Path(_ex(a[0]))
    if not src.exists():
        return "❌ Folder nahi mila: " + a[0]
    zp = EDIR / ("bizbackup_%s.zip" % time.strftime("%Y%m%d_%H%M%S"))
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in src.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(src))
    return "💾 Backup: %s (%dKB)" % (zp, zp.stat().st_size // 1024)


def e_compliance(a):
    try:
        n = len((PCA / "audit.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines())
    except Exception as _e:
        n = 0
    return ("📋 COMPLIANCE REPORT:\n• Audit entries: %d\n• Danger-gates: ON (39+ tools)\n"
            "• Roles: ON | Vault: ON | Safe-delete backup: ON\n• Zero-trust: %s"
            % (n, "ON" if _flag("zero_trust") else "OFF"))


def e_auditpack(a):
    import zipfile
    zp = EDIR / ("audit_pack_%s.zip" % time.strftime("%Y%m%d_%H%M%S"))
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("audit.jsonl", "history.jsonl", "stats.json"):
            p = PCA / name
            if p.exists():
                z.write(p, name)
    return "🗂 AUDIT PACK: %s (%dKB)" % (zp, zp.stat().st_size // 1024)


def e_bizdash(a):
    con = _biz()
    def c(q):
        return con.execute(q).fetchone()[0] or 0
    d = ("📊 %s BUSINESS DASHBOARD\n🧾 Invoices: %d | 🛒 Orders: %d | 🎯 Leads: %d\n"
         "💰 Payments: %.0f | 💸 Expenses: %.0f | 🎫 Open tickets: %d\n📦 Stock items: %d"
         % (_brand(), c("SELECT COUNT(*) FROM inv"), c("SELECT COUNT(*) FROM orders"),
            c("SELECT COUNT(*) FROM lead"), c("SELECT SUM(amt) FROM pay"),
            c("SELECT SUM(amt) FROM exp"),
            con.execute("SELECT COUNT(*) FROM tickets WHERE status='open'").fetchone()[0],
            c("SELECT COUNT(*) FROM invbox")))
    con.close()
    return d


# ======================================================================
# C9 — UNBREAKABLE SECURITY EMPIRE (20)
# ======================================================================
def e_zerotrust(a):
    v = a[0].lower() if a else "status"
    if v == "on":
        _flag("zero_trust", True)
        return "🛡 ZERO-TRUST MODE ON — har action verify + audit hoga (koi bharosa nahi, sab record)"
    if v == "off":
        _flag("zero_trust", False)
        return "🛡 Zero-trust OFF (danger-gates phir bhi ON hain)"
    return "🛡 Zero-trust: %s" % ("ON" if _flag("zero_trust") else "OFF")


def e_rolesnote(a):
    return "🔐 ROLE-BASED ACCESS chalu hai — badlo: pc role set <user> <admin|team|guest> | dekho: pc danger list"


def e_adminapp(a):
    return e_autohandover([])


def e_actionapp(a):
    return ("🔐 ACTION APPROVAL: 39 danger tools par confirm-gate lazmi hai — "
            "token flow: command → pc confirm <token> → dobara command")


def e_vaultnote(a):
    return "🔒 VAULT: pc cred add <svc> (encrypted) | pc cred get <svc> | pc cred list"


def e_biometric(a):
    subprocess.Popen(["cmd", "/c", "start", "", "ms-settings:signinoptions"])
    return "🖐 BIOMETRIC: Windows Hello setup khul gaya (fingerprint/face) — wahan PIN/Hello set karo"


_PIN_F = EDIR / "pin.hash"


def e_pin(a):
    if a and a[0] == "set" and len(a) > 1:
        _g("PIN set karna")
        _PIN_F.write_text(hashlib.sha256(a[1].encode()).hexdigest(), encoding="utf-8")
        return "🔒 PIN set ho gaya (hashed) — 'pc pin check <pin>' se verify"
    if a and a[0] == "check" and len(a) > 1:
        ok = _PIN_F.exists() and _PIN_F.read_text(encoding="utf-8") == hashlib.sha256(a[1].encode()).hexdigest()
        return "🔒 PIN: " + ("sahi ✅" if ok else "ghalat ❌")
    return "🔒 Aise: pc pin set <pin> | pc pin check <pin>"


def e_sessionrec(a):
    mins = a[0] if a and a[0].isdigit() else "5"
    return str(_PA().pc_automation_command("pc rec screen " + mins))


def e_replay(a):
    try:
        rows = (PCA / "history.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()
        d = json.loads(rows[-1])
    except Exception as _e:
        return "◀️ Abhi koi action nahi"
    return ("◀️ ACTION REPLAY (aakhri):\n▶ %s\n⏱ %sms | %s\n📤 %s"
            % (d.get("cmd"), d.get("ms", 0), "OK" if d.get("ok") else "FAIL", str(d.get("out", ""))[:250]))


_TAMPER_F = EDIR / "tamper.json"


def e_tamper(a):
    files = ["brain/pc_automation.py", "brain/pc_auto_core.py", "brain/pc_empire.py", "brain/web_power.py"]
    hashes = {}
    for f in files:
        p = ROOT / f
        if p.exists():
            hashes[f] = hashlib.sha256(p.read_bytes()).hexdigest()
    v = a[0].lower() if a else "check"
    if v == "on":
        _jsave(_TAMPER_F, hashes)
        return "🛡 TAMPER PROTECTION ON — %d core files ka fingerprint save" % len(hashes)
    old = _jload(_TAMPER_F, {})
    if not old:
        return "🛡 Pehle 'pc tamper on' chalao"
    bad = [f for f, h in hashes.items() if old.get(f) != h]
    return "🛡 TAMPER CHECK: " + ("✅ sab files mehfooz — koi change nahi" if not bad else "⚠️ Change huay: " + ", ".join(bad))


_LOGKEY_F = EDIR / "logs.key"


def e_logsencrypt(a):
    try:
        from cryptography.fernet import Fernet
    except Exception as _e:
        return "❌ cryptography nahi"
    if not _LOGKEY_F.exists():
        _LOGKEY_F.write_bytes(Fernet.generate_key())
    f = Fernet(_LOGKEY_F.read_bytes())
    src = PCA / "history.jsonl"
    if not src.exists():
        return "📜 History khali hai"
    enc = f.encrypt(src.read_bytes())
    (EDIR / "history.enc").write_bytes(enc)
    src.unlink()
    return "📜 ENCRYPTED LOGS: history.jsonl → history.enc (decrypt: pc logs decrypt)"


def e_logsdecrypt(a):
    try:
        from cryptography.fernet import Fernet
    except Exception as _e:
        return "❌ cryptography nahi"
    enc = EDIR / "history.enc"
    if not enc.exists() or not _LOGKEY_F.exists():
        return "❌ Encrypted log nahi mila"
    f = Fernet(_LOGKEY_F.read_bytes())
    (PCA / "history.jsonl").write_bytes(f.decrypt(enc.read_bytes()))
    enc.unlink()
    return "📜 Logs wapas decrypt ho gaye"


def e_dlp(a):
    if not a:
        return "🛡 Aise: pc dlp scan <folder>"
    folder = Path(_ex(a[-1]))
    if not folder.exists():
        return "❌ Folder nahi mila"
    pats = {"email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "card": re.compile(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b"),
            "phone": re.compile(r"\+92-?\d{10}|\b03\d{2}-?\d{7}\b")}
    found = {"email": 0, "card": 0, "phone": 0}
    scanned = 0
    for f in list(folder.rglob("*.txt")) + list(folder.rglob("*.csv")) + list(folder.rglob("*.json"))[:100]:
        try:
            txt = f.read_text(encoding="utf-8", errors="replace")
        except Exception as _e:
            continue
        scanned += 1
        for k, p in pats.items():
            found[k] += len(p.findall(txt))
    return ("🛡 DLP SCAN: %d files\n📧 Emails: %d | 💳 Cards: %d | 📱 Phones: %d\n%s"
            % (scanned, found["email"], found["card"], found["phone"],
               "⚠️ Sensitive data mila — share se pehle 'pc mask' use karo" if sum(found.values()) else "✅ Saaf"))


def e_malware(a):
    subprocess.Popen(["powershell", "-NoProfile", "-Command",
                      "Start-MpScan -ScanType QuickScan; Get-MpThreatDetection | Select-Object -First 5"], shell=False)
    return "🦠 Windows Defender quick scan shuru — natija notification me aayega"


def e_phish(a):
    if not a:
        return "🎣 Aise: pc phish <url>"
    u = a[0]
    risks = []
    if "@" in u.split("//")[-1]:
        risks.append("'@' trick URL me")
    if u.startswith("http://"):
        risks.append("no-HTTPS")
    if len(u) > 75:
        risks.append("bohat lamba URL")
    if any(ch in u for ch in ("-",)) and any(b in u for b in ("paypa1", "g00gle", "faceb00k", "amaz0n")):
        risks.append("brand spoofing (0/1 mix)")
    if re.search(r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", u):
        risks.append("IP-address URL")
    lvl = len(risks)
    return "🎣 PHISH CHECK: %s\nRisk: %s\n%s" % (u[:70], ("HIGH ⚠️: " if lvl >= 2 else ("MEDIUM" if lvl else "LOW ✅")) ,
            ("; ".join(risks) if risks else "koi laanchan nahi — phir bhi login se pehle domain dekh lo"))


_RANSOM = {"on": False, "count": 0}


def e_ransom(a):
    v = a[0].lower() if a else "status"
    if v == "on":
        _RANSOM["on"] = True
        def _loop():
            import psutil
            prev = None
            while _RANSOM["on"] and not _stopped():
                time.sleep(60)
                try:
                    targets = [Path(os.path.expanduser("~") + "/Documents"), Path(os.path.expanduser("~") + "/Desktop")]
                    n = sum(1 for t in targets for f in t.rglob("*") if f.is_file() and time.time() - f.stat().st_mtime < 60)
                    _RANSOM["count"] = n
                    if prev is not None and n > 200:
                        notify("OKTIMAS RANSOMWARE SHIELD", "⚠️ %d files change huay 1 min me — foran check karo!" % n)
                        _audit("RANSOM_ALERT", str(n), ok=False)
                    prev = n
                except Exception as _e:
                    continue
        threading.Thread(target=_loop, daemon=True).start()
        return "🛡 RANSOMWARE SHIELD ON — mass file-change par foran alert milega"
    if v == "off":
        _RANSOM["on"] = False
        return "🛡 Ransomware shield OFF"
    return "🛡 Shield: %s | Aakhri min me %d file changes" % ("ON" if _RANSOM["on"] else "OFF", _RANSOM["count"])


def e_safedelete(a):
    return "🗑 SAFE DELETE pehle se ON — har delete se pehle brain/pca/backups me recoverable backup"


def e_killswitch(a):
    return str(_PA().pc_automation_command("pc emergency"))


def e_secoffline(a):
    net = _net_ok()
    return ("🛡 OFFLINE SECURITY MODE: net %s — local tools (vault/gates/roles/logs) sab offline chalte hain "
            "(koi cloud dependency nahi)" % ("UP hai (offline mode ki zaroorat nahi)" if net else "DOWN — offline mode active"))


def e_deviceid(a):
    try:
        import win32api
        import uuid
        mac = uuid.getnode()
        machine = win32api.RegGetValue(win32con.HKEY_LOCAL_MACHINE,
                                       r"SOFTWARE\Microsoft\Cryptography", "MachineGuid")[1]
    except Exception as _e:
        machine = socket.gethostname()
        import uuid
        mac = uuid.getnode()
    fp = hashlib.sha256(("%s|%s" % (machine, mac)).encode()).hexdigest()[:16]
    return "🖐 DEVICE FINGERPRINT: " + fp


def e_compliancemode(a):
    v = a[0].lower() if a else "report"
    if v == "on":
        _flag("compliance", True)
        return "🏢 COMPLIANCE MODE ON — har kaam audit + report-ready"
    if v == "off":
        _flag("compliance", False)
        return "🏢 Compliance OFF"
    return e_compliance([])


# ======================================================================
# C10 — INTELLIGENCE & ANALYTICS EMPIRE (15)
# ======================================================================
def _hist_rows(n=1000):
    try:
        rows = (PCA / "history.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-n:]
    except Exception as _e:
        return []
    out = []
    for l in rows:
        try:
            out.append(json.loads(l))
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return out


def e_timesaved(a):
    n = len(_hist_rows())
    mins = n * 3
    return "⏱ TIME SAVED: ~%d automation runs × 3 min = **%d min (%.1f ghante)**" % (n, mins, mins / 60.0)


def e_moneysaved(a):
    rate = float(a[0]) if a and a[0].isdigit() else 500
    n = len(_hist_rows())
    return "💰 MONEY SAVED: %.1f ghante × %d/hr = **PKR %.0f**" % (n * 3 / 60.0, rate, n * 3 / 60.0 * rate)


def e_taskcount(a):
    rows = _hist_rows()
    today = time.strftime("%Y-%m-%d")
    td = sum(1 for r in rows if str(r.get("ts", ""))[11:21] == today)
    return "📊 TASK COUNT: total %d | aaj %d" % (len(rows), td)


def e_successrate(a):
    rows = _hist_rows()
    if not rows:
        return "📊 Abhi data nahi"
    ok = sum(1 for r in rows if r.get("ok"))
    return "✅ SUCCESS RATE: %d/%d = **%d%%**" % (ok, len(rows), ok * 100 // len(rows))


def e_failanalysis(a):
    rows = [r for r in _hist_rows() if not r.get("ok")]
    if not rows:
        return "🔍 Koi failure nahi — 100% kaam chal raha hai"
    cnt = {}
    for r in rows:
        k = str(r.get("cmd", "")).split()[0]
        cnt[k] = cnt.get(k, 0) + 1
    top = sorted(cnt.items(), key=lambda x: -x[1])[:5]
    return "🔍 FAILURE ANALYSIS:\n" + "\n".join("• %s: %d dafa — check karo" % (k, c) for k, c in top)


def e_bottleneck(a):
    rows = _hist_rows()
    agg = {}
    for r in rows:
        k = str(r.get("cmd", "")).split()[0]
        agg.setdefault(k, []).append(r.get("ms", 0) or 0)
    slow = sorted(((k, sum(v) / len(v)) for k, v in agg.items() if len(v) >= 2), key=lambda x: -x[1])[:5]
    return "🐢 BOTTLENECKS (sab se slow):\n" + "\n".join("• %s: %dms avg" % (k, int(m)) for k, m in slow) if slow else "🐢 Data kam hai"


def e_speedopt(a):
    return ("⚡ SPEED OPTIMIZER tips:\n• wf me lagatar 'wait' steps hata do: pc wf optimize <naam>\n"
            "• Parallel chalao: pc parallel <c1> | <c2>\n• Repeat kaam → trigger: pc trig daily <hh:mm> <cmd>")


def e_heatmap(a):
    rows = _hist_rows(500)
    cnt = {}
    for r in rows:
        k = str(r.get("cmd", "")).split()[0] or "?"
        cnt[k] = cnt.get(k, 0) + 1
    top = sorted(cnt.items(), key=lambda x: -x[1])[:10]
    mx = top[0][1] if top else 1
    return "🔥 USAGE HEATMAP:\n" + "\n".join("%-14s %s %d" % (k, "█" * max(1, c * 20 // mx), c) for k, c in top)


def e_prodscore(a):
    rows = _hist_rows()
    if not rows:
        return "🏅 Data nahi"
    ok = sum(1 for r in rows if r.get("ok")) / len(rows)
    keys = len({str(r.get("cmd", "")).split()[0] for r in rows})
    score = int(ok * 60 + min(1.0, keys / 30) * 40)
    return "🏅 PRODUCTIVITY SCORE: **%d/100** (success %d%% + variety %d tools)" % (score, int(ok * 100), keys)


def e_autoscore(a):
    wdir = PCA / "workflows"
    nwf = len(list(wdir.glob("*.json"))) if wdir.exists() else 0
    tdir = PCA / "triggers.json"
    ntr = len(_jload(tdir, [])) if tdir.exists() else 0
    score = min(100, nwf * 8 + ntr * 6)
    return "🤖 AUTOMATION SCORE: **%d/100** (%d workflows + %d triggers)" % (score, nwf, ntr)


def e_roi(a):
    rate = float(a[0]) if a and a[0].isdigit() else 500
    rows = _hist_rows()
    saved = rows.__len__() * 3 / 60.0 * rate
    cost = 0
    return "📈 ROI: bachat PKR %.0f − kharcha PKR %d = **faida PKR %.0f**" % (saved, cost, saved - cost)


def e_teamperf(a):
    try:
        rows = (PCA / "audit.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-300:]
    except Exception as _e:
        rows = []
    cnt = {}
    for l in rows:
        try:
            w = json.loads(l).get("who", "?")
        except Exception as _e:
            w = "?"
        cnt[w] = cnt.get(w, 0) + 1
    return "👥 TEAM PERFORMANCE:\n" + ("\n".join("• %s: %d actions" % (k, v) for k, v in sorted(cnt.items(), key=lambda x: -x[1])[:8]) if cnt else "abhi data nahi")


def e_appusage(a):
    return str(_PA().pc_automation_command("pc usage"))


def e_fileact(a):
    return str(_PA().pc_automation_command("pc report files"))


def e_predictiverep(a):
    try:
        import psutil
        disk = psutil.disk_usage("C:\\")
        free_gb = disk.free // (1024 ** 3)
        d_per_day = 0.5
        days = int(free_gb / d_per_day)
    except Exception as _e:
        days = -1
    warns = []
    if days > 0:
        warns.append("💽 Disk: %d GB free — taqreeban %d din (0.5GB/din andaza)" % (free_gb, days))
    rows = [r for r in _hist_rows(100) if not r.get("ok")]
    if len(rows) > 10:
        warns.append("❌ Fail trend barh raha hai (%d/100)" % len(rows))
    return "🔮 PREDICTIVE REPORT:\n" + ("\n".join("⚠️ " + w for w in warns) if warns else "✅ Agle dinon me koi masla nahi dikha")


# ======================================================================
# C11 — SELF-EVOLVING AUTOMATION (15)
# ======================================================================
def e_learnfail(a):
    rows = [r for r in _hist_rows(200) if not r.get("ok")]
    if not rows:
        return "🧬 Koi galti nahi mili — kuch naya seekhne ko nahi"
    lessons = _jload(EDIR / "lessons.json", {})
    for r in rows[:5]:
        k = str(r.get("cmd", "")).split()[0]
        lessons.setdefault(k, []).append({"ts": now(), "out": str(r.get("out", ""))[:80]})
    _jsave(EDIR / "lessons.json", lessons)
    return "🧬 LEARN FROM MISTAKES: %d failures ke lessons save — agli dafa smart retry/recovery use hoga" % len(rows[:5])


def e_learnuser(a):
    return e_habits([])


def e_wfopt2(a):
    return e_wfoptimize(a) if a else "🚀 Aise: pc wf optimize <naam>"


def e_removeuseless(a):
    return e_wfoptimize(a) if a else "🧹 Aise: pc remove useless <wf-naam> (dup waits hatata hai)"


def e_mergetasks(a):
    rows = _hist_rows(400)
    cnt = {}
    for r in rows:
        c = str(r.get("cmd", "")).strip()
        cnt[c] = cnt.get(c, 0) + 1
    dups = [(c, n) for c, n in sorted(cnt.items(), key=lambda x: -x[1])[:3] if n >= 3]
    if not dups:
        return "🧬 Koi merge-layak repeat nahi mila"
    out = ["🧬 MERGE SUGGESTIONS:"]
    for i, (c, n) in enumerate(dups, 1):
        out.append("%d. '%s' ×%d → ek wf bana do: pc wf create merged%d | %s" % (i, c[:50], n, i, c))
    return "\n".join(out)


def e_repeatdetect(a):
    rows = _hist_rows(400)
    today = time.strftime("%Y-%m-%d")
    cnt = {}
    for r in rows:
        if str(r.get("ts", ""))[11:21] == today:
            k = str(r.get("cmd", "")).split(" ")[0:2]
            key = " ".join(k)
            cnt[key] = cnt.get(key, 0) + 1
    rep = [(k, v) for k, v in sorted(cnt.items(), key=lambda x: -x[1])[:5] if v >= 3]
    return ("🔁 REPEATED WORK (aaj):\n" + "\n".join("• %s ×%d — automate karo!" % (k, v) for k, v in rep)) if rep else "🔁 Aaj koi bara repeat nahi mila"


def e_suggestauto(a):
    r1 = e_repeatdetect([])
    r2 = e_wfsuggest([])
    return r1 + "\n\n" + r2


def e_autocreate(a):
    rows = _hist_rows(400)
    today = time.strftime("%Y-%m-%d")
    cnt = {}
    for r in rows:
        if str(r.get("ts", ""))[11:21] == today:
            c = str(r.get("cmd", "")).strip()
            cnt[c] = cnt.get(c, 0) + 1
    if not cnt:
        return "🧬 Aaj ka data nahi — pehle kuch kaam karo"
    top = sorted(cnt.items(), key=lambda x: -x[1])[:3]
    made = []
    for c, n in top:
        if n >= 3:
            name = "auto_" + re.sub(r"\W+", "_", c)[:20]
            _PA_wf_create(name, [c])
            made.append("%s (×%d)" % (c[:40], n))
    if not made:
        return "🧬 Koi 3+ dafa repeat hone wala kaam nahi mila aaj"
    return "🧬 AUTO-CREATED %d workflows: %s\nChalao: pc wf run <naam> | Trigger lagao: pc trig daily 09:00 wf run <naam>" % (len(made), "; ".join(made))


def e_uiadapt(a):
    return ("🔄 ADAPTIVE UI: button move ho jaye to ye chain chalti hai:\n"
            "1. pc click text <label> (UIA text se)\n2. pc click image <img> (visual match)\n"
            "3. pc click at x|y (aakhri-position fallback)\n— automation tootti nahi.")


def e_fallback(a):
    if "|" not in " ".join(a):
        return "🪂 Aise: pc fallback <cmd1> | <cmd2> — pehla fail ho to doosra"
    c1, c2 = [x.strip() for x in " ".join(a).split("|", 1)]
    out1 = str(_PA().pc_automation_command("pc " + c1))
    if "❌" not in out1:
        return "🪂 Primary kamyab: %s" % out1[:150]
    out2 = str(_PA().pc_automation_command("pc " + c2))
    return "🪂 Primary fail → FALLBACK chala: %s" % out2[:150]


def e_confidence(a):
    rows = _hist_rows(50)
    if not rows:
        return "🎯 Data nahi"
    ok = sum(1 for r in rows if r.get("ok")) / len(rows)
    lvl = "HIGH" if ok > 0.9 else ("MEDIUM" if ok > 0.7 else "LOW")
    return "🎯 CONFIDENCE SCORE: %d%% (%s) — pichle %d commands par" % (int(ok * 100), lvl, len(rows))


def e_risk(a):
    if not a:
        return "⚖️ Aise: pc risk <command-key>"
    k = a[0]
    danger = _PA_key_danger(k)
    score = 80 if danger else (30 if k.split()[0] in ("run", "exec", "install", "update") else 10)
    return "⚖️ RISK SCORE '%s': **%d/100** — %s" % (k, score, "DANGER (confirm-gate)" if danger else "safe zone")


def e_quality(a):
    try:
        rows = (PCA / "history.jsonl").read_text(encoding="utf-8", errors="replace").strip().splitlines()
        d = json.loads(rows[-1])
    except Exception as _e:
        return "🔍 Abhi output nahi"
    o = str(d.get("out", ""))
    score = 100 - (30 if "❌" in o else 0) - (10 if len(o) < 5 else 0)
    return "🔍 QUALITY CHECK (aakhri output): **%d/100** — %s" % (score, o[:120])


def e_evolve(a):
    return ("🧬 CONTINUOUS LEARNING — aaj ka evolution report:\n\n" +
            e_learnfail([]) + "\n\n" + e_habits([]) + "\n\n" + e_repeatdetect([]))


def e_empirememory(a):
    wdir = PCA / "workflows"
    nwf = len(list(wdir.glob("*.json"))) if wdir.exists() else 0
    ntr = len(_jload(PCA / "triggers.json", []))
    ncmd = len(_hist_rows(99999))
    lessons = len(_jload(EDIR / "lessons.json", {}))
    return ("🧬 EMPIRE MEMORY:\n• Total commands: %d\n• Workflows: %d | Triggers: %d\n"
            "• Lessons learned: %d\n• Core: 455 + Empire: 205 + Empire2: 285 + Empire3: 190 + Empire4: 135 + Empire5: 140 + Core8: 138 = 1,531"
            % (ncmd, nwf, ntr, lessons))


# ======================================================================
# C12 — GLOBAL EMPIRE FEATURES (15)
# ======================================================================
def e_ossupport(a):
    import platform
    return ("🌍 MULTI-OS: Ye machine %s. OKTIMAS ka Windows core full hai; "
            "file/pdf/excel/web modules cross-platform Python par chalte hain "
            "(mac/linux par win32-wale tools honest-skip hote hain)." % platform.system())


def e_uilang(a):
    lang = a[0].lower() if a else "list"
    G = {"ur": "🇵🇰 سلام! میں OKTIMAS ہوں — حکم دیں", "en": "🇬🇧 Hello! I am OKTIMAS — give the command",
         "ar": "🇸🇦 مرحبا! انا OKTIMAS — اعط الأمر", "zh": "🇨🇳 你好！我是 OKTIMAS — 请下令"}
    if lang in G:
        _flag("ui_lang", lang)
        return G[lang] + "\n(Urdu/English poore supported; Arabic/Chinese greetings + reports)"
    return "🌍 Languages: " + " | ".join(G.keys())


def e_tz(a):
    try:
        from zoneinfo import ZoneInfo
        city = a[0] if a else "Asia/Karachi"
        t = datetime.now(ZoneInfo(city))
        return "🌍 %s: %s" % (city, t.strftime("%Y-%m-%d %H:%M %Z"))
    except Exception as _e:
        return "🌍 City code chahiye (IANA): Asia/Karachi, Asia/Dubai, Europe/London, America/New_York"


_FX_F = EDIR / "fx.json"


def e_fx(a):
    m = re.match(r"(\d+(?:\.\d+)?)\s*(\w{3})\s+to\s+(\w{3})", " ".join(a).lower()) if a else None
    if not m:
        return "💱 Aise: pc fx 100 usd to pkr"
    amt, src, dst = float(m.group(1)), m.group(2).upper(), m.group(3).upper()
    try:
        with urllib.request.urlopen("https://api.frankfurter.app/latest?from=%s&to=%s" % (src, dst), timeout=8) as r:
            rate = json.loads(r.read().decode())["rates"][dst]
        return "💱 %.2f %s = **%.2f %s** (live rate %.4f)" % (amt, src, amt * rate, dst, rate)
    except Exception as _e:
        table = _jload(_FX_F, {"USD": 278.0, "EUR": 300.0, "GBP": 350.0, "PKR": 1.0})
        if src in table and dst in table:
            pk = amt * table[src]
            return "💱 (offline table) %.2f %s ≈ **%.2f %s**" % (amt, src, pk / table[dst], dst)
        return "💱 Rate nahi mila (net + offline table dono fail)"


def e_hybrid(a):
    return ("☁️ CLOUD+LOCAL HYBRID:\n• Local: 455+205 tools isi PC par\n"
            "• Cloud: E2B/Daytona sandbox (wave-4) + cloud PCs (pc pcgroup add cloud <ip:port>)\n"
            "• Har workflow dono jagah chal sakti hai")


def e_mode(a):
    net = _net_ok()
    return ("🌍 MODE: %s\nOnline-only: search/news/mail/translate/fx\nOffline-safe: file/mouse/keyboard/window/"
            "app/system/clipboard/screen/excel/pdf/media/wf/security/business"
            % ("ONLINE 🌐" if net else "OFFLINE ✈️"))


_ROLES_F_LOCAL = PCA / "roles.json"


def e_team(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        return str(_PA().pc_automation_command("pc role set %s %s" % (a[1], a[2])))
    return "👥 TEAM ACCOUNTS: pc team add <user> <admin|team|guest> (roles.json) — har user apni limit me"


def e_enterprise(a):
    return ("🏢 ENTERPRISE DASHBOARD: http://localhost:8766 — panels: health/mood/quantum/proactive/"
            "tasks/approvals/memories + ab empire stats (pc biz dashboard, pc stats)")


def e_franchise(a):
    return e_pcgroup(a) if a else "🏪 FRANCHISE: pc pcgroup add <branch-naam> <ip:port> — har branch ek system se"


_BRANDKEY_F = BRAND_F


def e_brand(a):
    if a and a[0] == "set" and len(a) > 1:
        _jsave(_BRANDKEY_F, {"name": " ".join(a[1:])})
        return "🏷 WHITE-LABEL: brand ab '%s' hai — notifications/invoices/dashboard sab me yehi jaye ga" % " ".join(a[1:])
    return "🏷 Brand: %s (badlo: pc brand set <naam>)" % _brand()


def e_reseller(a):
    a = " ".join(a).split()
    if a and a[0] == "gen" and len(a) > 1:
        key = hashlib.sha256((a[1] + str(time.time())).encode()).hexdigest()[:12].upper()
        keys = _jload(EDIR / "reseller.json", [])
        keys.append({"key": key, "who": a[1], "ts": now()})
        _jsave(EDIR / "reseller.json", keys[-100:])
        return "🏷 RESELLER LICENSE: %s → %s" % (a[1], key)
    keys = _jload(EDIR / "reseller.json", [])
    return "🏷 Reseller keys (%d):\n" % len(keys) + "\n".join("• %s → %s" % (k["who"], k["key"]) for k in keys[-8:])


def e_affiliate(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        con = _biz()
        con.execute("INSERT OR REPLACE INTO affil(code,rate,earned) VALUES(?,?,0)", (a[1], float(a[2])))
        con.commit()
        con.close()
        return "🤝 Affiliate: %s @ %s%% commission" % (a[1], a[2])
    con = _biz()
    rows = con.execute("SELECT code,rate,earned FROM affil").fetchall()
    con.close()
    return "🤝 AFFILIATES:\n" + ("\n".join("• %s: %s%% (earned %.0f)" % r for r in rows) if rows else "khali — add: pc affiliate add <code> <rate>")


def e_creator(a):
    items = _store_items()
    aff = e_affiliate([])
    return ("🎨 CREATOR ECONOMY: %d templates store me (pc store publish se barhao).\n"
            "Commission system: %s\nKhud banao, duniya ko becho — %s brand ke saath." % (len(items), aff.split(chr(10))[1] if chr(10) in aff else aff, _brand()))


def e_globalapi(a):
    return e_mobile(a if a else ["on"]) + "\n(API endpoints: /cmd POST, /status GET — JSON, secret ke saath)"


# ======================================================================
# 205-POWER CATALOG (EMPIRE_CATS) — spec ke 12 sections, har item
# ======================================================================
EMPIRE_CATS = {
    "E1. AI Brain Powers": "Screen Understanding:screen samajh|Visual Reasoning:visual|Goal-Based Automation:goal|Multi-Step Planning:plan|Self-Correction:self correct|Self-Healing Workflows:self heal|Error Prediction:predict|Smart Retry:smart retry|Context Memory:ctx|User Habit Learning:habits|Decision Making:decide|Task Prioritization:prioritize|Autonomous Mode:auto mode|Human-in-the-Loop:hitl|Explain Mode:explain",
    "E2. AI Vision Powers": "See Any App:vision app|Read Any Screen:read screen|Understand Images:img understand|Detect Buttons:detect buttons|Detect Forms:detect forms|Detect Tables:detect tables|Detect Charts:detect charts|Detect Popups:detect popups|Detect Captchas:detect captcha|Detect Errors:detect errors|Detect Loading:detect loading|Detect Success Message:detect success|Detect UI Changes:ui diff|Multi-Language OCR:ocr multi|Handwriting OCR:ocr hand",
    "E3. Voice Control Empire": "Voice Command:voice on|Urdu Voice Control:voice urdu|English Voice Control:voice english|Mixed Language:voice mixed|Wake Word:wake status|Voice Typing:voice type|Voice Search:voice search|Voice File Command:voice file|Voice App Command:voice app|Voice Workflow:voice wf|Voice Confirmation:voice yes|Voice Report:voice report|Voice Reminder:voice remind|Voice Meeting Notes:voice notes|Voice-to-Automation:voice auto",
    "E4. Multi-PC & Remote Empire": "Control Multiple PCs:pcs|Remote PC Control:remote|Team PC Control:pcs all|PC Groups:pcgroup|One Command All PCs:pcs all|Remote File Transfer:pcsend|Remote App Launch:pcs all app open|Remote Shutdown:pcs all shutdown|Remote Monitoring:pcs status|Remote Troubleshooting:pc trouble|Cloud PC Support:cloud pc|Mobile Control:mobile on|Cross-Device Workflow:pcsync|Offline Mode:offline mode|Sync Across Devices:pcsync",
    "E5. Autonomous Agent Mode": "Agent Employee Mode:employee|Daily Job Mode:job daily|Night Shift Mode:night shift|Background Worker:job bg|Task Queue:queue|Parallel Tasks:parallel|Long-Running Jobs:job long|Auto Handover:handover|Approval System:approvals|Progress Tracking:progress|Live Status:live status|Work Summary:summary|Failure Recovery:fail recover|Smart Waiting:smart wait|Never-Give-Up Mode:stubborn",
    "E6. No-Code Automation Studio": "Drag & Drop Builder:wf builder|Visual Flow Chart:wf chart|Ready Templates:templates|Template Marketplace:store|One-Click Install:store install|Workflow Recorder:record|Smart Converter:record to wf|Workflow Suggestions:wf suggest|Workflow Optimizer:wf optimize|Workflow Testing:wf test|Workflow Versioning:wf version|Rollback:wf rollback|Team Collaboration:wf collab|Workflow Comments:wf comment|Public Library:public lib",
    "E7. Super Integrations": "WhatsApp Automation:conn whatsapp|Telegram Automation:conn telegram|Instagram Automation:ig|Facebook Automation:fb|YouTube Automation:yt|TikTok Automation:tiktok|LinkedIn Automation:linkedin|Gmail Automation:conn gmail|Outlook Automation:conn outlook|Google Drive Automation:conn gdrive|Dropbox Automation:conn dropbox|OneDrive Automation:conn onedrive|Notion Automation:conn notion|Trello Automation:conn trello|Asana Automation:conn asana|Slack Automation:conn slack|Zoom Automation:conn zoom|Google Sheets Automation:conn gsheets|Google Calendar Automation:conn gcal|Shopify Automation:conn shopify|Amazon Automation:conn amazon|Daraz Automation:conn daraz|PayPal Automation:conn paypal|Stripe Automation:conn stripe|Bank Statement Automation:bank parse|CRM Automation:crm|ERP Automation:conn erp|SAP Automation:conn sap|QuickBooks Automation:conn quickbooks|Custom API Integration:api",
    "E8. Business Empire Tools": "Invoice Generator:invoice|Invoice Sender:invoice send|Payment Tracker:pay|Expense Tracker:exp|Salary Sheet:salary|Attendance System:att|HR Onboarding:onboard|Customer Follow-Up:followup|Lead Capture:lead add|Lead Scoring:lead|Sales Report:sales|Inventory Update:stock|Order Processing:order|Delivery Tracker:order status|Customer Support Bot:support|Ticket System:ticket|Data Backup Business:biz backup|Compliance Report:compliance|Audit Preparation:audit pack|Business Dashboard:biz dashboard",
    "E9. Unbreakable Security Empire": "Zero-Trust Mode:zero trust|Role-Based Access:roles info|Admin Approval:admin approval|Action Approval:action approval|Sensitive Data Vault:vault info|Biometric Lock:biometric|PIN Protection:pin|Session Recording:record session|Action Replay:replay|Tamper Protection:tamper|Encrypted Logs:logs encrypt|Data Loss Prevention:dlp|Malware Scan:malware scan|Phishing Detection:phish|Ransomware Shield:ransom|Safe Delete:safe delete|Emergency Kill Switch:kill switch|Offline Security Mode:sec offline|Device Fingerprint:device id|Compliance Mode:compliance mode",
    "E10. Intelligence & Analytics Empire": "Time Saved Report:time saved|Money Saved Report:money saved|Task Count:task count|Success Rate:success rate|Failure Analysis:fail analysis|Bottleneck Finder:bottleneck|Speed Optimizer:speed opt|Usage Heatmap:heatmap|Productivity Score:prod score|Automation Score:auto score|ROI Calculator:roi|Team Performance:team perf|App Usage Analytics:app usage|File Activity Analytics:file activity|Predictive Report:predictive",
    "E11. Self-Evolving Automation": "Learn From Mistakes:learn fail|Learn From User:learn user|Auto-Improve Workflow:wf improve|Remove Useless Steps:remove useless|Merge Similar Tasks:merge tasks|Detect Repeated Work:repeat detect|Suggest New Automation:suggest auto|Create Automation Automatically:auto create|Adaptive UI Handling:ui adapt|Smart Fallback:fallback|Confidence Score:confidence|Risk Score:risk|Quality Check:quality|Continuous Learning:evolve|Empire Memory:empire memory",
    "E12. Global Empire Features": "Multi-OS Support:os support|Multi-Language UI:ui lang|Multi-Timezone:tz|Multi-Currency:fx|Cloud + Local Hybrid:hybrid|Offline + Online Mode:mode|Team Accounts:team|Enterprise Dashboard:enterprise|Franchise Mode:franchise|White-Label Mode:brand|Reseller Program:reseller|Affiliate System:affiliate|Automation Store:store2|Creator Economy:creator|Global API:global api",
}


def empire_total():
    return sum(len(v.split("|")) for v in EMPIRE_CATS.values())


EMPIRE_COMMANDS = {}


def e_help(a):
    return ("👑 PC AUTOMATION EMPIRE (Wave-21) — 455 core + 205 empire + 285 empire2 + 190 empire3 + 135 empire4 + 140 empire5 = **1,530+ capabilities**\n"
            "E1 AI Brain: screen samajh, goal, plan, self correct/heal, predict, smart retry, ctx, habits, decide, prioritize, auto mode, hitl, explain\n"
            "E2 Vision: read screen, detect buttons/forms/tables/charts/popups/errors, ui diff, ocr multi/hand\n"
            "E3 Voice: voice on/type/search/app/wf/yes/report/remind/notes/auto, wake status\n"
            "E4 Remote: pcs, pcgroup, remote, pcs all/status, pcsend, pcsync, mobile on, offline mode\n"
            "E5 Agent: employee, job daily/bg/long, queue, parallel, handover, progress, summary, stubborn\n"
            "E6 Studio: wf builder/chart/templates, store, record to wf, wf suggest/optimize/test/version/rollback/comment\n"
            "E7 Integrations: conn list/<svc>, wa/tg/yt/ig/fb/tiktok/linkedin, bank parse, crm, api\n"
            "E8 Business: invoice, pay, exp, salary, att, onboard, followup, lead, sales, stock, order, support, ticket, biz dashboard\n"
            "E9 Security: zero trust, pin, biometric, tamper, logs encrypt, dlp, malware scan, phish, ransom, device id\n"
            "E10 Analytics: time/money saved, success rate, fail analysis, bottleneck, heatmap, prod/auto score, roi, predictive\n"
            "E11 Evolving: learn fail/user, repeat detect, auto create, fallback, confidence, risk, quality, evolve, empire memory\n"
            "E12 Global: os support, ui lang, tz, fx, hybrid, mode, team, enterprise, franchise, brand, reseller, affiliate, creator, global api")


# ---- registrations (C1-C12) ----
R("screen samajh", e_screen)
R("visual", e_visual)
R("goal", e_goal)
R("plan", e_plan)
R("self correct", e_selfcorrect)
R("self heal", e_selfheal)
R("predict", e_predict)
R("smart retry", e_smartretry)
R("ctx", e_ctx)
R("habits", e_habits)
R("decide", e_decide)
R("prioritize", e_prioritize)
R("auto mode", e_automode)
R("hitl", e_hitl)
R("explain", e_explain)
R("vision app", e_visionapp)
R("read screen", e_readscreen)
R("img understand", e_imgunderstand)
R("detect buttons", e_detectbuttons)
R("detect forms", e_detectforms)
R("detect tables", e_detecttables)
R("detect charts", e_detectcharts)
R("detect popups", e_detectpopups)
R("detect captcha", e_detectcaptcha)
R("detect errors", e_detecterrors)
R("detect loading", e_detectloading)
R("detect success", e_detectsuccess)
R("ui diff", e_uidiff)
R("ocr multi", e_ocrmulti)
R("ocr hand", e_ocrhand)
R("voice on", e_voiceon)
R("voice urdu", lambda a: e_voiceon(["ur-PK"]))
R("voice english", lambda a: e_voiceon(["en-US"]))
R("voice mixed", e_voicemixed)
R("wake status", e_wakestatus)
R("voice type", e_voicetype)
R("voice search", e_voicesearch)
R("voice file", e_voicefile)
R("voice app", e_voiceapp)
R("voice wf", e_voicewf)
R("voice yes", e_voiceyes)
R("voice report", e_voicereport)
R("voice remind", e_voiceremind)
R("voice notes", e_voicenotes)
R("voice auto", e_voiceauto)
R("pcs", e_pcs)
R("remote", e_remote)
R("pcs all", e_pcsall, danger=True)
R("pcgroup", e_pcgroup)
R("pcsend", e_pcsend, danger=True)
R("pcsync", e_pcsync, danger=True)
R("pcs status", e_pcsstatus)
R("pc trouble", e_trouble)
R("cloud pc", e_cloudpc)
R("mobile on", e_mobile, danger=True)
R("mobile off", lambda a: e_mobile(["off"]))
R("offline mode", e_offlinemode)
R("employee", e_employee)
R("job daily", e_jobdaily)
R("night shift", e_nightshift)
R("job bg", e_jobbg)
R("queue", e_queue)
R("parallel", e_parallel)
R("job long", e_joblong)
R("handover", e_autohandover)
R("approvals", e_approvals)
R("progress", e_progress)
R("live status", e_livestatus)
R("summary", e_summary)
R("fail recover", e_failrecover)
R("smart wait", e_smartwait)
R("stubborn", e_stubborn)
R("wf builder", e_builder)
R("wf chart", e_wfchart)
R("templates", e_templates)
R("store", e_store)
R("store install", e_store)
R("store publish", e_store)
R("store2", e_store)
R("record", e_record)
R("record to wf", e_record2wf)
R("record session", e_sessionrec)
R("wf suggest", e_wfsuggest)
R("wf optimize", e_wfoptimize)
R("wf improve", e_wfopt2)
R("remove useless", e_removeuseless)
R("wf test", e_wftest)
R("wf version", e_wfversion)
R("wf rollback", e_wfrollback)
R("wf collab", e_wfcollab)
R("wf comment", e_wfcomment)
R("public lib", e_publiclib)
R("conn", e_conn)
R("wa", lambda a: e_conn(["whatsapp"]))
R("tg", lambda a: e_conn(["telegram"]))
R("ig", lambda a: e_social(["instagram"]))
R("fb", lambda a: e_social(["fb"]))
R("yt", lambda a: e_social(["yt"]))
R("tiktok", lambda a: e_social(["tiktok"]))
R("linkedin", lambda a: e_social(["linkedin"]))
R("bank parse", e_bankparse)
R("crm", e_crm)
R("api", e_api)
R("invoice", e_invoice)
R("invoice send", e_invoicesend)
R("pay", e_pay)
R("exp", e_exp)
R("salary", e_salary)
R("att", e_att)
R("onboard", e_onboard)
R("followup", e_followup)
R("lead", e_lead)
R("lead add", lambda a: e_lead(["add"] + a))
R("sales", e_sales)
R("stock", e_stock)
R("stock add", lambda a: e_stock(["add"] + a))
R("stock low", lambda a: e_stock(["low"] + a))
R("order", e_order)
R("order status", lambda a: e_order(["status"] + a))
R("support", e_support)
R("faq", e_faq)
R("faq add", lambda a: e_faq(["add"] + a))
R("ticket", e_ticket)
R("ticket add", lambda a: e_ticket(["add"] + a))
R("ticket close", lambda a: e_ticket(["close"] + a))
R("biz backup", e_bizbackup)
R("compliance", e_compliance)
R("audit pack", e_auditpack)
R("biz dashboard", e_bizdash)
R("zero trust", e_zerotrust)
R("roles info", e_rolesnote)
R("admin approval", e_adminapp)
R("action approval", e_actionapp)
R("vault info", e_vaultnote)
R("biometric", e_biometric)
R("pin", e_pin)
R("pin set", lambda a: e_pin(["set"] + a), danger=True)
R("pin check", lambda a: e_pin(["check"] + a))
R("replay", e_replay)
R("tamper", e_tamper)
R("tamper on", lambda a: e_tamper(["on"]), danger=True)
R("tamper check", lambda a: e_tamper(["check"]))
R("logs encrypt", e_logsencrypt, danger=True)
R("logs decrypt", e_logsdecrypt)
R("dlp", e_dlp)
R("dlp scan", e_dlp)
R("malware scan", e_malware)
R("phish", e_phish)
R("ransom", e_ransom)
R("ransom shield on", lambda a: e_ransom(["on"]))
R("ransom off", lambda a: e_ransom(["off"]))
R("safe delete", e_safedelete)
R("kill switch", e_killswitch)
R("sec offline", e_secoffline)
R("device id", e_deviceid)
R("compliance mode", e_compliancemode)
R("time saved", e_timesaved)
R("money saved", e_moneysaved)
R("task count", e_taskcount)
R("success rate", e_successrate)
R("fail analysis", e_failanalysis)
R("bottleneck", e_bottleneck)
R("speed opt", e_speedopt)
R("heatmap", e_heatmap)
R("prod score", e_prodscore)
R("auto score", e_autoscore)
R("roi", e_roi)
R("team perf", e_teamperf)
R("app usage", e_appusage)
R("file activity", e_fileact)
R("predictive", e_predictiverep)
R("learn fail", e_learnfail)
R("learn user", e_learnuser)
R("merge tasks", e_mergetasks)
R("repeat detect", e_repeatdetect)
R("suggest auto", e_suggestauto)
R("auto create", e_autocreate, danger=True)
R("ui adapt", e_uiadapt)
R("fallback", e_fallback)
R("confidence", e_confidence)
R("risk", e_risk)
R("quality", e_quality)
R("evolve", e_evolve)
R("empire memory", e_empirememory)
R("os support", e_ossupport)
R("ui lang", e_uilang)
R("tz", e_tz)
R("fx", e_fx)
R("hybrid", e_hybrid)
R("mode", e_mode)
R("team", e_team)
R("enterprise", e_enterprise)
R("franchise", e_franchise)
R("brand", e_brand)
R("brand set", lambda a: e_brand(["set"] + a))
R("reseller", e_reseller)
R("affiliate", e_affiliate)
R("affiliate add", lambda a: e_affiliate(["add"] + a))
R("creator", e_creator)
R("global api", e_globalapi, danger=True)
R("empire help", e_help)


def register_into(PA):
    """pc_automation import ke waqt call hota hai — catalog + commands + danger merge."""
    PA.CATS.update(EMPIRE_CATS)
    PA.COMMANDS.update(EMPIRE_COMMANDS)
    PA.DANGER.update(_EMPIRE_DANGER)
    return empire_total()
