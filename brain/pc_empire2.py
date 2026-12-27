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

"""PC EMPIRE 2 (Wave-23) — Remaining 285 Advanced Powers (16 sections).

♿ Accessibility | 🎓 Education | 🎨 Creative | 🎮 Gaming | 🏠 Smart Home/IoT |
🩺 Health | 💼 Freelancer | 🛒 E-commerce | 🏢 Industry | 🧪 Research |
🧠 Local AI/Privacy | 🧑‍💻 Power User | 🌐 Communication | 📅 Life OS |
🏭 Industrial | 🧭 Wow Features

455 core + 205 empire + 285 empire2 + 190 empire3 + 135 empire4 + 140 empire5 + 138 core8 = 1,531+ capabilities.
Zero-LLM routing; LLM sirf jahan user content mange (grammar/proposal).
Danger tools modes (kid/safe/exam) me block hote hain.
"""

import hashlib
import json
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

from brain.pc_auto_core import PCA, ROOT, NeedConfirm, _ex, _g, _home, _ps, now, notify, role

EDIR = PCA / "empire2"
EDIR.mkdir(exist_ok=True)
DB2 = PCA / "empire2.db"
MODES_F = EDIR / "modes.json"
ALIASES_F = EDIR / "aliases.json"
DEVICES_F = EDIR / "iot_devices.json"
BRANDKIT_F = EDIR / "brandkit.json"
ROUTINES_F = EDIR / "routines.json"
SCRIPTS_D = EDIR / "scripts"
SCRIPTS_D.mkdir(exist_ok=True)

EMPIRE2_COMMANDS = {}
_EMPIRE2_DANGER = set()

TOTAL_ALL = "455 core + 205 empire + 285 empire2 + 190 empire3 + 135 empire4 + 140 empire5 = **1,530+ capabilities**"


def _jload(p, d):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception as _e:
        return d


def _jsave(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def _fmt(fmt):
    return datetime.now().strftime(fmt)


def _PA():
    import brain.pc_automation as PA
    return PA


def _pc(cmd):
    try:
        return str(_PA().pc_automation_command("pc " + cmd))
    except Exception as e:
        return "❌ " + cmd + ": " + str(e)[:120]


def _db2():
    con = sqlite3.connect(DB2)
    return con


DOMAIN_TABLES = {
    "re": ("re", "title,area,price,note"),
    "plead": ("plead", "name,type,phone,note"),
    "tenant": ("tenant", "name,property,rent,status"),
    "hosp": ("hosp", "patient,doctor,date,note"),
    "patient": ("patient", "name,age,issue,note"),
    "pharma": ("pharma", "medicine,qty,expiry,note"),
    "school": ("school", "student,class,fee,status"),
    "hotel": ("hotel", "guest,room,days,status"),
    "resto": ("resto", "table_no,items,total,status"),
    "gym": ("gym", "member,plan,expiry,status"),
    "salon": ("salon", "client,service,time,status"),
    "fleet": ("fleet", "vehicle,driver,route,status"),
    "warehouse": ("warehouse", "item,qty,inout,note"),
    "construction": ("construction", "project,stage,expense,note"),
    "legal": ("legal", "case_no,client,next_date,note"),
    "client2": ("client2", "name,service,rate,note"),
    "proj": ("proj", "name,client,deadline,status"),
    "feedback": ("feedback", "client,score,note,note2"),
    "product": ("product", "name,price,stock,note"),
    "review": ("review", "product,stars,note,note2"),
    "supplier": ("supplier", "name,items,contact,note"),
    "ret": ("ret", "order,reason,status,ts2"),
    "assign": ("assign", "subject,due,status,note"),
    "citation": ("citation", "paper,link,used,note"),
    "vocab": ("vocab", "word,meaning,lang,box"),
    "goal2": ("goal2", "goal,target,progress,note"),
    "calllog": ("calllog", "who,direction,dur,note"),
    "expense2": ("expense2", "desc,amt,paid_by,note"),
    "portfolio": ("portfolio", "title,desc,link,note"),
    "snippet": ("snippet", "name,lang,code,note"),
    "homework": ("homework", "subject,task,due,status"),
    "timelog": ("timelog", "task,dur,note,note2"),
    "subs": ("subs", "name,price,renewal,note"),
    "budget": ("budget", "date,cat,amt,note"),
    "templog": ("templog", "reading,temp,note,note2"),
    "invoice2": ("invoice2", "client,item,amt,note"),
    "pricehist": ("pricehist", "name,price,note,note2"),
    "claim": ("claim", "policy,claim,amount,status"),
}


def _tadd(tab, vals):
    name, cols = DOMAIN_TABLES[tab]
    collist = cols.split(",")
    vals = list(vals)[: len(collist)] + [""] * (len(collist) - len(vals))
    con = _db2()
    con.execute("CREATE TABLE IF NOT EXISTS %s (id INTEGER PRIMARY KEY AUTOINCREMENT, %s, ts TEXT)"
                % (name, ",".join("%s TEXT" % c for c in collist)))
    con.execute("INSERT INTO %s(%s,ts) VALUES(%s,?)" % (name, ",".join(collist), ",".join("?" * len(collist))),
                vals + [now()])
    con.commit()
    con.close()
    return "%s ✔ %s" % (tab, " | ".join(str(v)[:24] for v in vals if str(v).strip()))


def _tlist(tab, n=10):
    name, cols = DOMAIN_TABLES[tab]
    collist = cols.split(",")
    con = _db2()
    con.execute("CREATE TABLE IF NOT EXISTS %s (id INTEGER PRIMARY KEY AUTOINCREMENT, %s, ts TEXT)"
                % (name, ",".join("%s TEXT" % c for c in collist)))
    rows = con.execute("SELECT %s,ts FROM %s ORDER BY id DESC LIMIT %d" % (cols, name, n)).fetchall()
    con.close()
    if not rows:
        return "📭 %s khali — add: p2 %s add ..." % (tab, tab)
    return "%s (%d recent):\n" % (tab.upper(), len(rows)) + "\n".join(
        "• " + " | ".join(str(x)[:28] for x in r[:-1] if str(x).strip()) + "  [%s]" % str(r[-1])[:10] for r in rows)


def _dom(tab, label):
    def h(a):
        a = " ".join(a).split()
        if a and a[0] == "add" and len(a) > 1:
            return "📝 " + _tadd(tab, a[1:])
        if a and a[0] == "find" and len(a) > 1:
            rows_all = _tlist(tab, 200)
            hits = [ln for ln in rows_all.splitlines() if a[1].lower() in ln.lower()]
            return ("🔍 " + label + " search:\n" + "\n".join(hits[:10])) if hits else "🔍 Kuch nahi mila: " + a[1]
        return "📋 " + label + "\n" + _tlist(tab)
    return h


def _track(kind, val=""):
    con = _db2()
    con.execute("CREATE TABLE IF NOT EXISTS track (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, val TEXT, ts TEXT)")
    con.execute("INSERT INTO track(kind,val,ts) VALUES(?,?,?)", (kind, str(val)[:200], now()))
    con.commit()
    con.close()


def _trackrep(kind, n=8):
    con = _db2()
    con.execute("CREATE TABLE IF NOT EXISTS track (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, val TEXT, ts TEXT)")
    rows = con.execute("SELECT val,ts FROM track WHERE kind=? ORDER BY id DESC LIMIT ?", (kind, n)).fetchall()
    today = time.strftime("%Y-%m-%d")
    tn = con.execute("SELECT COUNT(*) FROM track WHERE kind=? AND ts LIKE ?", (kind, today + "%")).fetchone()[0]
    dates = sorted({r[0][:10] for r in con.execute("SELECT ts FROM track WHERE kind=?", (kind,)).fetchall()})
    con.close()
    streak = 0
    d = datetime.now().date()
    dset = {datetime.strptime(x, "%Y-%m-%d").date() for x in dates if len(x) == 10}
    while d in dset:
        streak += 1
        d -= timedelta(days=1)
    out = ["📊 %s — aaj %d entry | 🔥 streak %d din" % (kind.upper(), tn, streak)]
    out += ["• %s  %s" % (str(v)[:60], str(t)[:16]) for v, t in rows]
    return "\n".join(out)


def _remind_in(mins, msg):
    return _pc("remind %s|%s" % (mins, msg))


# ---------------------------------------------------------------- modes
def _modes():
    return _jload(MODES_F, {})


def _mode_on(name):
    m = _modes()
    m[name] = now()
    _jsave(MODES_F, m)


def _mode_off(name):
    m = _modes()
    m.pop(name, None)
    _jsave(MODES_F, m)


_BLOCK_IN = ("kid", "safe", "exam")


def R2(key, fn, danger=False):
    def _w(a, _f=fn, _k=key):
        md = _modes()
        if danger:
            for b in _BLOCK_IN:
                if md.get(b):
                    return "🛡 %s mode ON hai — '%s' allowed nahi (band karne ke liye: pc %s off)" % (b.capitalize(), _k, b)
        out = _f(a)
        try:
            with open(EDIR / "history.jsonl", "a", encoding="utf-8") as _h:
                _h.write(json.dumps({"t": now(), "k": _k, "a": " ".join(str(x) for x in a)[:120],
                                     "r": str(out)[:80]}, ensure_ascii=False) + "\n")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return out
    EMPIRE2_COMMANDS[key] = _w
    if danger:
        _EMPIRE2_DANGER.add(key)


# ---------------------------------------------------------------- tts / stt
def _say(text, out=None):
    out = out or str(EDIR / ("say_%d.mp3" % int(time.time())))
    try:
        from tools.tts_fallback import generate_voice
        generate_voice(text[:600], out)
        return out
    except Exception as e:
        return "❌ TTS: " + str(e)[:120]


def _hear(path, srt=False):
    try:
        from tools.whisper_stt import transcribe
        return str(transcribe(path, make_srt=srt))
    except Exception as e:
        return "❌ STT: " + str(e)[:120]


# ---------------------------------------------------------------- docx/pptx
def _docx(title, sections, out=None):
    out = out or str(EDIR / ("%s_%d.docx" % (re.sub(r"\W+", "_", title)[:24], int(time.time()))))
    from docx import Document
    d = Document()
    d.add_heading(title, 0)
    for h, items in sections:
        d.add_heading(h, 1)
        for it in items:
            d.add_paragraph(str(it))
    d.save(out)
    return out


def _pptx(title, slides, out=None):
    out = out or str(EDIR / ("%s_%d.pptx" % (re.sub(r"\W+", "_", title)[:24], int(time.time()))))
    from pptx import Presentation
    pr = Presentation()
    s = pr.slides.add_slide(pr.slide_layouts[0])
    s.shapes.title.text = title
    for h, lines in slides:
        sl = pr.slides.add_slide(pr.slide_layouts[1])
        sl.shapes.title.text = h
        sl.placeholders[1].text = "\n".join(lines)
    pr.save(out)
    return out


# ---------------------------------------------------------------- design (PIL)
_DEF_BRAND = {"name": "OKTIMAS", "bg": "#0b1e3f", "accent": "#ffd166", "text": "#ffffff", "font": "arial"}


def _brand():
    b = dict(_DEF_BRAND)
    b.update(_jload(BRANDKIT_F, {}))
    return b


def _font(sz, bold=True):
    try:
        from PIL import ImageFont
        for f in (("arialbd.ttf" if bold else "arial.ttf"), "arial.ttf"):
            try:
                return ImageFont.truetype(f, sz)
            except Exception as _e:
                continue
        return ImageFont.load_default()
    except Exception as _e:
        from PIL import ImageFont
        return ImageFont.load_default()


def _hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) if len(h) == 6 else (11, 30, 63)


def _design(kind, l1, l2=""):
    b = _brand()
    sizes = {"poster": (1080, 1350), "banner": (1500, 500), "thumbnail": (1280, 720),
             "card": (1050, 600), "logo": (800, 800)}
    w, hgt = sizes.get(kind, (1080, 1080))
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w, hgt), _hex2rgb(b["bg"]))
    dr = ImageDraw.Draw(img)
    ac = _hex2rgb(b["accent"])
    dr.rectangle([0, hgt - 18, w, hgt], fill=ac)
    if kind == "logo":
        cx, cy = w // 2, hgt // 2 - 40
        dr.ellipse([cx - 190, cy - 190, cx + 190, cy + 190], outline=ac, width=14)
        f = _font(150)
        t = (b["name"][:1] or "O").upper()
        tw = dr.textlength(t, font=f)
        dr.text((cx - tw / 2, cy - 95), t, font=f, fill=ac)
        f2 = _font(52)
        nw = dr.textlength(b["name"], font=f2)
        dr.text((cx - nw / 2, cy + 220), b["name"], font=f2, fill=_hex2rgb(b["text"]))
    else:
        pad = 70
        f1 = _font(84 if kind != "card" else 64)
        y = hgt // 3
        for chunk in _wrap(l1, int((w - 2 * pad) / 44)):
            dr.text((pad, y), chunk, font=f1, fill=_hex2rgb(b["text"]))
            y += 100
        if l2:
            f2 = _font(44)
            yy = y + 30
            for chunk in _wrap(l2, int((w - 2 * pad) / 24)):
                dr.text((pad, yy), chunk, font=f2, fill=ac)
                yy += 60
        f3 = _font(34, bold=False)
        dr.text((pad, hgt - 70), b["name"], font=f3, fill=ac)
    out = EDIR / ("%s_%d.png" % (kind, int(time.time())))
    img.save(out)
    return str(out)


def _wrap(t, n):
    words = (t or "").split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines or [""]


# ---------------------------------------------------------------- iot
def _devs():
    return _jload(DEVICES_F, {})


def _iot(name, action):
    d = _devs().get(name)
    if not d:
        known = ", ".join(_devs().keys()) or "koi nahi"
        return ("🔌 Device '%s' configured nahi — add karo: pc iot add %s <base-url> <on-path> <off-path>\n"
                "Configured: %s" % (name, name, known))
    url = (d.get("base", "").rstrip("/") + (d.get("on") if action == "on" else d.get("off", "")))
    if not url or url.rstrip("/") == d.get("base", "").rstrip("/"):
        return "🔌 '%s' ka %s path set nahi (pc iot add %s ...)" % (name, action, name)
    try:
        import requests
        r = requests.get(url, timeout=6)
        return "🔌 %s → %s ✅ (HTTP %s)" % (name, action, r.status_code)
    except Exception as e:
        return "🔌 %s → %s ❌ %s" % (name, action, str(e)[:90])


# ======================================================================
# A1 ACCESSIBILITY (20)
# ======================================================================
def a_screen_reader(a):
    shot = _pc("shot full")
    if "❌" in shot:
        return shot
    txt = _pc("ocr screen")
    body = txt.replace("🖼", "").replace("📄", "").strip()[:500] or "screen khali"
    p = _say("Screen par likha hai. " + re.sub(r"[^\w\s]", " ", body)[:450])
    return "♿ SCREEN READER:\n" + body[:300] + ("\n🔊 Bola gaya: " + p if p and not p.startswith("❌") else "")


def a_doc_read(a):
    t = " ".join(a).strip()
    if not t:
        return "♿ Aise: pc doc read <file.pdf>"
    p = _ex(t)
    try:
        from pypdf import PdfReader
        txt = " ".join((pg.extract_text() or "") for pg in PdfReader(p).pages[:5])
    except Exception as e:
        return "❌ " + str(e)[:100]
    txt = re.sub(r"\s+", " ", txt).strip()
    if not txt:
        return "❌ Document ka text nahi mila"
    mp3 = _say(txt[:2800])
    return "♿ DOC READ: %d chars nikale, awaz file: %s" % (len(txt), mp3)


def a_voice_nav(a):
    return ("♿ VOICE NAVIGATION: 'pc voice on' chalao — phir bolein: click / scroll up / scroll down / enter.\n"
            "(Empire-1 voice engine + mouse tools dono wired hain)")


def _a11y_flag(label, key, extra=""):
    s = _jload(EDIR / "a11y2.json", {})
    s[key] = not s.get(key)
    _jsave(EDIR / "a11y2.json", s)
    on = "ON ✅" if s[key] else "OFF"
    return "♿ %s: %s%s" % (label, on, ("\n" + extra) if extra and s[key] else "")


def a_eye_mode(a):
    out = _a11y_flag("Eye-Friendly Mode", "eye", "💡 Brightness kam kar di gayi (40%)")
    _pc("brightness 40")
    return out


def a_large_text(a):
    return _a11y_flag("Large Text Mode", "large", "🔍 Windows: Settings > Accessibility > Text size — profile save ho gaya")


def a_voice_mouse(a):
    return ("🖱 VOICE MOUSE: bolein 'click' (left), 'double click', 'scroll up/down', 'move left/right'.\n"
            "Wake: 'pc voice on' ke baad ye commands mouse tools par chale hain.")


def a_stt(a):
    return _pc("voice type")


def a_tts(a):
    t = " ".join(a)
    if not t:
        return "🔊 Aise: pc tts <text>"
    p = _say(t)
    return "🔊 TTS ready: %s" % p


def a_subtitles(a):
    f = " ".join(a).strip()
    if not f:
        return "📝 Aise: pc subtitles <audio/video file>"
    return "📝 SUBTITLES:\n" + _hear(_ex(f), srt=True)


_LIVE = {"th": None}


def a_live_caption(a):
    if a and a[0] == "stop":
        _LIVE["th"] = None
        return "🛑 Live captions band"
    if _LIVE.get("th"):
        return "📝 Live captions pehle se ON"
    import queue
    q = queue.Queue()

    def loop():
        try:
            import speech_recognition as sr
            rec = sr.Recognizer()
            mic = sr.Microphone()
            f = open(EDIR / "live_captions.txt", "a", encoding="utf-8")
            with mic as src:
                rec.adjust_for_ambient_noise(src, duration=1)
            while _LIVE.get("th"):
                try:
                    with mic as src:
                        aud = rec.listen(src, timeout=4, phrase_time_limit=8)
                    txt = rec.recognize_google(aud, language="ur-PK")
                except Exception as _e:
                    continue
                f.write("[%s] %s\n" % (now(), txt))
                f.flush()
            f.close()
        except Exception as e:
            notify("Caption error: " + str(e)[:60])

    _LIVE["th"] = threading.Thread(target=loop, daemon=True)
    _LIVE["th"].start()
    return "📝 LIVE CAPTIONS ON → %s (band: pc live caption stop)" % (EDIR / "live_captions.txt")


def a_voice_alert(a):
    notify("🆘 EMERGENCY VOICE ALERT — Hassan ko foran khabar karo!")
    p = _say("Emergency! Foran madad ki zaroorat hai.")
    return "🆘 ALERT bheja diya (notification + voice %s)" % p


def a_focus_assist(a):
    _mode_on("focus") if a and a[0] != "off" else _mode_off("focus")
    on = "ON" if (a and a[0] != "off") else "OFF"
    return "🎯 FOCUS ASSIST %s — notifications silent, distractions kam" % on


# A1 (baqi)
def a_auto_type(a):
    return ("⌨ AUTO TYPING: bolein aur wo type hoga — 'pc voice type' (STT + type tools wired).\n"
            "Disabled users: 'pc stt' + 'pc auto type' combo se poori typing hands-free")


def a_sign_support(a):
    s = _jload(EDIR / "a11y2.json", {})
    s["sign"] = True
    _jsave(EDIR / "a11y2.json", s)
    notify("👁 VISUAL ALERT MODE (deaf support) — ab alerts bare flash popup me aayenge")
    return "🤟 SIGN SUPPORT ON — alerts visual flash + caption file dono me"


# ======================================================================
# A2 EDUCATION (20)
# ======================================================================
def e2_studyplan(a):
    subs = " ".join(a).split()
    if not subs:
        return "📚 Aise: pc study plan math physics urdu"
    days = ["Somvar", "Mangal", "Budh", "Jumerat", "Jumma", "Hafta", "Itwaar"]
    lines = ["📚 STUDY PLAN (is hafte):"]
    for i, d in enumerate(days):
        s = subs[i % len(subs)]
        lines.append("%d. %s — %s (2 ghante: 1h parhai + 30m practice + 30m revision)" % (i + 1, d, s.capitalize()))
    p = EDIR / ("studyplan_%s.txt" % time.strftime("%Y%m%d"))
    p.write_text("\n".join(lines), encoding="utf-8")
    _remind_in(30, "Study time! Plan: " + subs[0])
    return "\n".join(lines) + "\n💾 " + str(p) + " + 30 min baad reminder set"


def e2_homework(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 1:
        return "📓 " + _tadd("homework", a[1:])
    if a and a[0] == "done" and len(a) > 1:
        con = _db2()
        con.execute("UPDATE homework SET status='done' WHERE id=?", (a[1],))
        con.commit()
        con.close()
        return "✅ Homework #%s done" % a[1]
    return "📓 HOMEWORK\n" + _tlist("homework")


def e2_notes(a):
    t = " ".join(a).strip()
    if not t:
        return "🗒 Aise: pc notes make photosynthesis"
    try:
        from brain.web_power import smart_search
        data = str(smart_search(t, raw=6, top=5))
    except Exception as _e:
        data = "(offline — khud likhein)"
    p = EDIR / ("notes_%s.md" % re.sub(r"\W+", "_", t)[:30])
    p.write_text("# NOTES: %s\n\n%s\n\n— OKTIMAS (%s)" % (t, data[:3000], now()), encoding="utf-8")
    return "🗒 NOTES ban gaye: %s\n%s" % (p, data[:400])


def e2_pdfsum(a):
    f = " ".join(a).strip()
    if not f:
        return "📄 Aise: pc pdf summary book.pdf"
    try:
        from pypdf import PdfReader
        txt = " ".join((pg.extract_text() or "") for pg in PdfReader(_ex(f)).pages[:15])
    except Exception as e:
        return "❌ " + str(e)[:100]
    sents = [s.strip() for s in re.split(r"[.!?]", txt) if len(s.strip()) > 40]
    freq = {}
    for w in re.findall(r"[a-zA-Z]{4,}", txt.lower()):
        freq[w] = freq.get(w, 0) + 1
    scored = sorted(((sum(freq.get(w.lower(), 0) for w in re.findall(r"[a-zA-Z]{4,}", s)) / (len(s.split()) + 8)), s) for s in sents)
    top = [s for _, s in sorted(scored, reverse=True)[:7]]
    return "📄 SUMMARY (%s):\n" % f + "\n".join("• " + s[:220] for s in top) if top else "❌ Text nahi mila"


def e2_flash(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        return "🃏 " + _tadd("vocab", [a[1], " ".join(a[2:]), "en", "1"])
    if a and a[0] == "quiz":
        con = _db2()
        rows = con.execute("SELECT word,meaning FROM vocab ORDER BY RANDOM() LIMIT 5").fetchall()
        con.close()
        if not rows:
            return "🃏 Pehle cards add karo: pc flashcards add <word> <meaning>"
        return "🃏 QUICK QUIZ:\n" + "\n".join("%d. %s = ?" % (i, w) for i, (w, m) in enumerate(rows, 1)) + \
            "\nJawab: " + " | ".join("%s=%s" % (w, m) for w, m in rows)
    return "🃏 Flashcards:\n" + _tlist("vocab")


def e2_examremind(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🎓 Aise: pc exam remind <ghante> <exam-ka-naam>"
    return "🎓 " + _remind_in(float(a[0]) * 60, "EXAM: " + " ".join(a[1:]))


def e2_classjoin(a):
    t = " ".join(a).strip()
    if not t:
        return "💻 Aise: pc class join <link> [<minute-baad>]"
    parts = t.split()
    url = parts[0]
    if len(parts) > 1 and parts[1].isdigit():
        _remind_in(float(parts[1]) * 60, "CLASS JOIN: " + url)
    _pc("web open " + url)
    return "💻 CLASS JOIN: link khola %s%s" % (url, (" + reminder %s min" % parts[1]) if len(parts) > 1 else "")


def e2_lecrec(a):
    return "🎤 " + _pc("rec screen 60") + "\n(baad me: pc lecture trans <file> se text)"


def e2_lectrans(a):
    f = " ".join(a).strip()
    if not f:
        return "📝 Aise: pc lecture trans <audio/video>"
    return "📝 LECTURE TEXT:\n" + _hear(_ex(f))


def e2_paperfind(a):
    t = " ".join(a).strip()
    if not t:
        return "🔎 Aise: pc paper find transformer models"
    try:
        from brain.web_power import web_power_command
        return "🔎 RESEARCH PAPERS:\n" + str(web_power_command("smart search %s research paper pdf arxiv" % t))
    except Exception as e:
        return "❌ " + str(e)[:100]


def e2_citation(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 1:
        return "📚 " + _tadd("citation", a[1:])
    return "📚 CITATIONS:\n" + _tlist("citation")


def e2_plagiarism(a):
    t = " ".join(a).strip()
    if not t:
        return "🕵 Aise: pc plagiarism <text ya file>"
    p = _ex(t)
    if Path(p).exists():
        t = Path(p).read_text(encoding="utf-8", errors="replace")[:2000]
    words = set(re.findall(r"[a-zA-Z]{5,}", t.lower()))
    if not words:
        return "❌ Kafi text nahi mila"
    try:
        from brain.web_power import smart_search
        blob = str(smart_search(" ".join(list(words)[:8]), raw=6, top=5)).lower()
    except Exception as _e:
        return "❌ Plagiarism check ke liye internet chahiye"
    hit = [w for w in words if w in blob]
    score = int(100 * len(hit) / len(words))
    return "🕵 PLAGIARISM: %d%% overlap (%d/%d unique words web par bhi mile)\n%s" % (
        score, len(hit), len(words), "⚠️ Paraphrase karna behtar hoga" if score > 40 else "✅ Theek lagta hai")


def e2_grammar(a):
    t = " ".join(a).strip()
    if not t:
        return "✍ Aise: pc grammar check <text>"
    fixes = []
    if "  " in t:
        fixes.append("double spaces")
    for bad, good in (("\\bteh\\b", "the"), ("\\brecieve\\b", "receive"), ("\\bwich\\b", "which"),
                      ("\\bdont\\b", "don't"), ("\\bcant\\b", "can't"), ("\\bteached\\b", "taught")):
        if re.search(bad, t, re.I):
            fixes.append(good)
    t2 = re.sub(r"\s+", " ", t).strip()
    t2 = t2[0].upper() + t2[1:] if t2 else t2
    if not t2.endswith((".", "!", "?")):
        t2 += "."
        fixes.append("full stop")
    try:
        from brain.universal_llm import universal_llm
        improved = str(universal_llm.ask("Sirf ye text grammar-fix kar ke do, koi explanation nahi: " + t[:600]))
        if improved and len(improved) > 5 and "❌" not in improved[:5]:
            t2 = improved.strip()[:900]
            fixes.append("AI polish")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "✍ GRAMMAR:\n%s\n(Fixes: %s)" % (t2, ", ".join(fixes) or "sab theek")


def e2_slides(a):
    t = " ".join(a).strip() or "Presentation"
    try:
        p = _pptx(t, [("Introduction", [t, "OKTIMAS se bana"]), ("Key Points", ["Point 1", "Point 2", "Point 3"]),
                      ("Details", ["Yahan apni detail likhein"]), ("Summary", ["Shukriya"])])
        return "🎨 SLIDES ready: " + p
    except Exception as e:
        return "❌ " + str(e)[:120]


def e2_reportfmt(a):
    t = " ".join(a).strip() or "Report"
    try:
        p = _docx(t, [("Introduction", [t + " ka report"]), ("Findings", ["Finding 1", "Finding 2"]),
                      ("Conclusion", ["Ye report OKTIMAS ne %s ko format ki" % now()])])
        return "📄 REPORT (formatted): " + p
    except Exception as e:
        return "❌ " + str(e)[:120]


def e2_langlearn(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) >= 3:
        return "🗣 " + _tadd("vocab", [a[1], " ".join(a[2:]), "ur", "1"])
    con = _db2()
    row = con.execute("SELECT word,meaning FROM vocab ORDER BY RANDOM() LIMIT 1").fetchone()
    con.close()
    if not row:
        return "🗣 Aise: pc lang learn add <english> <urdu>"
    _track("study", "word: " + row[0])
    return "🗣 AAJ KA WORD: %s = %s\n(Roz naya word: pc lang learn)" % row


def e2_typing(a):
    a = " ".join(a).split()
    if a and a[0] == "test" and len(a) > 1:
        try:
            wpm = float(a[1])
        except ValueError:
            return "⌨ Aise: pc typing test <wpm>"
        _track("typing", "%d wpm" % wpm)
        return "⌨ Typing %d WPM record ✅ (average: pc typing report)" % wpm
    return "⌨ TYPING TUTOR:\n" + _trackrep("typing", 5) + "\nTest: pc typing test <apna-wpm>"


def e2_streak(a):
    return "🔥 STUDY STREAK:\n" + _trackrep("study", 7)


# ======================================================================
# A3 CREATIVE (20)
# ======================================================================
def c_imgai(a):
    t = " ".join(a).strip()
    if not t:
        return "🖼 Aise: pc img ai sunset over mountains"
    try:
        from tools.image_gen import generate_image
        r = str(generate_image(t))
        return "🖼 AI IMAGE:\n" + r[:400]
    except Exception as e:
        return "❌ " + str(e)[:150]


def c_design(kind, label):
    def h(a):
        t = " ".join(a).strip()
        if not t:
            return "%s Aise: pc %s <title> | <subtitle>" % (label, kind)
        parts = [x.strip() for x in t.split("|")]
        p = _design(kind, parts[0], parts[1] if len(parts) > 1 else _brand()["name"])
        return "%s ready: %s" % (label, p)
    return h


def c_resume(a):
    a = " ".join(a).strip()
    if not a:
        return "💼 Aise: pc resume make Ali | 3 saal Python developer | 0300-1234567"
    parts = [x.strip() for x in a.split("|")]
    name = parts[0] if parts else "Naam"
    sections = [("Personal", [name] + parts[2:]), ("Experience", parts[1:2] or ["—"]), ("Skills", ["Python", "Automation", "AI"]),
                ("References", ["Pur mangwa lunga"])][:4]
    try:
        p = _docx("Resume - " + name, sections)
        return "💼 RESUME ready: " + p
    except Exception as e:
        return "❌ " + str(e)[:120]


def c_invoicedesign(a):
    return "🧾 " + _pc("invoice " + (" ".join(a) if a else "Customer Item 1 1000")) + \
        "\n(Branding: pc brandkit set — invoice apne brand colors ke saath PDF banta hai)"


def c_videoedit(a):
    try:
        from tools.video_editor import edit_command
        return "🎬 " + str(edit_command(" ".join(a)))
    except Exception as e:
        return "❌ " + str(e)[:120]


def c_reel(a):
    a = " ".join(a).split()
    if not a:
        return "📱 Aise: pc reel make <video.mp4> [<start-sec>]"
    try:
        from tools.video_editor import resize, trim
        src = _ex(a[0])
        start = float(a[1]) if len(a) > 1 else 0
        t = trim(src, start, start + 30)
        out = resize(t, "1080x1920")
        return "📱 REEL ready (30s vertical): %s" % out
    except Exception as e:
        return "❌ " + str(e)[:120]


def c_podcast(a):
    f = " ".join(a).strip()
    if not f:
        return "🎙 Aise: pc podcast clean <audio.mp3>"
    import subprocess
    src = _ex(f)
    out = str(EDIR / ("podcast_clean_%d.mp3" % int(time.time())))
    r = subprocess.run(["ffmpeg", "-y", "-i", src, "-af", "highpass=f=80,afftdn=nf=-25,loudnorm", out],
                       capture_output=True, text=True, timeout=300)
    return "🎙 PODCAST CLEAN: %s (%s)" % (out, "OK" if Path(out).exists() else r.stderr[-120:])


def c_voiceover(a):
    t = " ".join(a).strip()
    if not t:
        return "🎙 Aise: pc voiceover <script text>"
    p = _say(t.replace("|", "."), out=str(EDIR / ("voiceover_%d.mp3" % int(time.time()))))
    return "🎙 VOICEOVER: " + p


def c_substyle(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🎨 Aise: pc sub style <video> <srt>"
    try:
        from tools.video_editor import burn_subtitles
        out = burn_subtitles(_ex(a[0]), _ex(a[1]))
        return "🎬 Styled subtitles burn: %s" % out
    except Exception as e:
        return "❌ " + str(e)[:120]


def _pil_photo(fn, label):
    def h(a):
        f = " ".join(a).strip()
        if not f:
            return "🖼 Aise: pc %s <photo>" % label.split(" ")[0].lower()
        try:
            from PIL import Image, ImageEnhance, ImageOps
            src = _ex(f.split()[0])
            img = Image.open(src).convert("RGB")
            img = fn(img)
            out = EDIR / ("%s_%d.png" % (re.sub(r"\W+", "_", label)[:14], int(time.time())))
            img.save(out)
            return "%s done: %s" % (label, out)
        except Exception as e:
            return "❌ " + str(e)[:120]
    return h


def c_object_remove(a):
    a = " ".join(a).split()
    if len(a) < 5:
        return "🪄 Aise: pc object remove <photo> <x> <y> <w> <h> — us hissay ko blur kar deta hai"
    try:
        from PIL import Image, ImageFilter
        img = Image.open(_ex(a[0])).convert("RGB")
        x, y, w, h = map(int, a[1:5])
        region = img.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(24))
        img.paste(region, (x, y))
        out = EDIR / ("objremoved_%d.png" % int(time.time()))
        img.save(out)
        return "🪄 Object hata diya (blur): %s" % out
    except Exception as e:
        return "❌ " + str(e)[:120]


def c_bg_change(a):
    a = " ".join(a).split()
    if not a:
        return "🎨 Aise: pc bg change <photo> [#ff0000]"
    try:
        from PIL import Image
        img = Image.open(_ex(a[0])).convert("RGB")
        col = _hex2rgb(a[1] if len(a) > 1 and a[1].startswith("#") else "#0b1e3f")
        px = img.load()
        w, h = img.size
        for yy in range(0, h, 2):
            for xx in range(0, w, 2):
                r, g, b = px[xx, yy]
                if r > 235 and g > 235 and b > 235:
                    for dy in range(2):
                        for dx in range(2):
                            if xx + dx < w and yy + dy < h:
                                px[xx + dx, yy + dy] = col
        out = EDIR / ("bgchange_%d.png" % int(time.time()))
        img.save(out)
        return "🎨 Background badal diya: %s" % out
    except Exception as e:
        return "❌ " + str(e)[:120]


def c_brandkit(a):
    a = " ".join(a).split()
    if a and a[0] == "set" and len(a) >= 3:
        d = {"name": a[1], "bg": a[2], "accent": a[3] if len(a) > 3 else "#ffd166", "text": "#ffffff"}
        _jsave(BRANDKIT_F, d)
        return "🏷 Brand kit save: %s (bg %s, accent %s) — ab poster/banner/logo/card sab isi style me" % (d["name"], d["bg"], d["accent"])
    return "🏷 BRAND KIT: %s\n(Badlo: pc brandkit set Naam #0b1e3f #ffd166)" % _brand()["name"]
# ============================================================
# A4. GAMING EMPIRE (15 powers)
# ============================================================
import os

_GAMES_F = EDIR / "games.json"

def g_add(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🎮 Aise likho: game add <naam> <exe-path-ya-launcher>"
    g = _jload(_GAMES_F, {})
    g[a[0].lower()] = " ".join(a[1:])
    _jsave(_GAMES_F, g)
    return f"🎮 Game '{a[0]}' save. Chalao: pc game run {a[0]}"

def g_run(a):
    a = " ".join(a).split()
    g = _jload(_GAMES_F, {})
    if not a:
        return "🎮 Games: " + (", ".join(sorted(g)) or "koi nahi — pehle: pc game add <naam> <exe>")
    name = a[0].lower()
    if name not in g:
        return f"❌ '{name}' save nahi. Saved: {', '.join(sorted(g)) or 'kuch nahi'}"
    _pc(f"run exe {g[name]}")
    return f"🚀 {name} launch ho raha hai..."

def g_optimize(a):
    out = _pc("win list")
    heavy = [ln.strip() for ln in out.splitlines()
             if any(k in ln.lower() for k in ("chrome", "edge", "spotify", "discord", "slack", "teams", "zoom", "telegram"))]
    msg = "🎮 GAME OPTIMIZER — abhi ke windows:\n" + out[:700]
    if heavy:
        msg += "\n⚠️ Ye heavy apps background me hain — band karo: pc win close <naam>\n" + "\n".join(heavy[:8])
    return msg

def g_fps(a):
    _ps("powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c")
    return "⚡ FPS Boost: High Performance power plan ON. Game chalao!"

def g_rec(a):
    mins = a[0] if a and a[0].isdigit() else "60"
    _pc(f"rec screen {mins}")
    return f"🔴 Gameplay recording start ({mins} min). Rokne ke liye: pc rec screen stop"

def g_highlight(a):
    vids = []
    for d in (PCA / "recordings", EDIR, Path.home() / "Videos"):
        if d.exists():
            vids += [p for p in d.glob("*.*") if p.suffix.lower() in (".mp4", ".avi", ".mkv")]
    if not vids:
        return "🎬 Koi recording nahi mili. Pehle: pc game rec 60 — phir highlight banao."
    src = max(vids, key=lambda p: p.stat().st_mtime)
    out = EDIR / ("highlight_%s.mp4" % _fmt("%Y%m%d_%H%M%S"))
    from tools import video_editor as VE
    VE.trim(str(src), str(out), 0, 30)
    VE.resize(str(out), "1080x1920")
    return f"🎬 Highlight ready ({src.name} se 30s, reel size): {out}"

def g_stream_start(a):
    obs = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "obs-studio" / "bin" / "64bit" / "obs64.exe"
    if obs.exists():
        _pc(f"run exe {obs}")
        return "📡 OBS stream studio launch ho raha hai..."
    return "❌ OBS nahi mila (" + str(obs) + "). OBS install karo ya batao stream software kahan hai."

def g_stream_alerts(a):
    f = EDIR / "stream_alerts.json"
    if a and a[0] in ("off", "stop", "band"):
        _jsave(f, {"on": False})
        return "🔕 Stream alerts OFF."
    _jsave(f, {"on": True, "follow": "Thanks for the follow!", "sub": "Welcome to the empire!"})
    return "🔔 Stream alerts ON (follow/sub messages set). off karne ke liye: pc stream alerts off"

def g_chat_mod(a):
    a = " ".join(a).split()
    f = EDIR / "chat_filter.json"
    if a and a[0] in ("list", "show"):
        d = _jload(f, {"banned": []})
        return "🛡️ Banned words: " + (", ".join(d["banned"]) or "kuch nahi")
    if len(a) >= 2 and a[0] == "add":
        d = _jload(f, {"banned": []})
        d["banned"].extend(w.lower() for w in a[1:])
        _jsave(f, d)
        return f"🛡️ {len(a)-1} word filter me add."
    return "🛡️ Aise likho: pc chat mod add <word1> <word2> | pc chat mod list"

def g_clip_upload(a):
    _pc("open " + str(EDIR))
    return ("📤 Clips folder khul gaya. Upload ke liye: pc webpower open youtube.com/upload\n"
            "(direct auto-upload platform policy todti hai — manual safe hai)")

def g_backup(a):
    src = Path(os.environ.get("USERPROFILE", "")) / "Documents"
    saves = [p for p in src.rglob("*") if p.is_dir() and p.name.lower() in
             ("saves", "savegames", "saved games")]
    if not saves:
        return "💾 Koi game saves folder nahi mila (Documents me). Path batao: pc game backup <path>"
    import zipfile
    out = EDIR / f"game_backup_{_fmt('%Y%m%d')}.zip"
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for s in saves:
            for f in s.rglob("*"):
                if f.is_file():
                    z.write(f, f.relative_to(src)); n += 1
    return f"💾 Backup ho gaya: {n} files → {out.name}"

def g_mods(a):
    a = " ".join(a).split()
    f = EDIR / "mods.json"
    if a and a[0] in ("list", "show"):
        return "🧩 Mods: " + (_jload(f, {}).get("enabled") and ", ".join(_jload(f, {}).get("enabled", [])) or "koi nahi")
    if len(a) >= 2 and a[0] in ("on", "off"):
        d = _jload(f, {"enabled": []})
        m = a[1].lower()
        if a[0] == "on" and m not in d["enabled"]:
            d["enabled"].append(m)
        if a[0] == "off" and m in d["enabled"]:
            d["enabled"].remove(m)
        _jsave(f, d)
        return f"🧩 Mod '{m}' {a[0].upper()}. Active: {', '.join(d['enabled']) or 'kuch nahi'}"
    return "🧩 Aise likho: pc mod on <naam> | pc mod off <naam> | pc mod list"

def g_controller(a):
    a = " ".join(a).split()
    f = EDIR / "controller_map.json"
    if a and a[0] in ("show", "list"):
        return "🎮 Controller map: " + json.dumps(_jload(f, {}), ensure_ascii=False)
    if len(a) >= 3 and a[0] == "set":
        d = _jload(f, {})
        d[a[1]] = a[2]
        _jsave(f, d)
        return f"🎮 {a[1]} → {a[2]} map ho gaya."
    return "🎮 Aise likho: pc controller set A dash | pc controller show"

def g_macro(a):
    a = " ".join(a).split()
    f = EDIR / "macro_profiles.json"
    if len(a) >= 2 and a[0] == "set":
        d = _jload(f, {})
        d[a[1]] = " ".join(a[2:])
        _jsave(f, d)
        return f"🎯 Macro '{a[1]}' save. Chalao: pc macro play {a[1]}"
    if len(a) >= 2 and a[0] == "play":
        d = _jload(f, {})
        if a[1] not in d:
            return f"❌ Macro '{a[1]}' nahi. Saved: {', '.join(d) or 'kuch nahi'}"
        keys = d[a[1]].split()
        for k in keys[:20]:
            _pc(f"hotkey {k}")
        return f"🎯 Macro '{a[1]}' chal gaya ({len(keys)} steps)."
    return "🎯 Aise likho: pc macro set combo ctrl+a ctrl+c | pc macro play combo"

def g_antlag(a):
    out = _pc("win list")
    return ("🛡️ ANTI-LAG: background windows dekho aur heavy band karo:\n" + out[:600] +
            "\nTip: pc focus mode on → notifications band + game performance priority.")

def g_time(a):
    mins = a[0] if a and a[0].isdigit() else "30"
    _track("game", f"{mins} min")
    return f"⏱️ {mins} min gaming track ho gaya. Streak dekho: pc game time streak"

# ============================================================
# A5. SMART HOME & IOT EMPIRE (20 powers)
# ============================================================
def iot_add(a):
    a = " ".join(a).split()
    if len(a) < 4:
        return "🏠 Aise likho: iot add lights|http://on-url|http://off-url|dim-url\n(webhook local Tuya/Home Assistant/MQTT bridge ka URL)"
    d = _devs()
    d[a[0].lower()] = {"on": a[1], "off": a[2], "extra": a[3]}
    _jsave(DEVICES_F, d)
    return f"🏠 Device '{a[0]}' add. Control: pc iot lights on / off / dim"

def iot_dev(a):
    a = " ".join(a).split()
    if len(a) < 2:
        d = _devs()
        return "🏠 Devices: " + (", ".join(sorted(d)) or "koi nahi — pc iot add <naam> <urls>")
    name, act = a[0].lower(), a[1].lower()
    return _iot(name, act)

def _iot_named(dev, label):
    return iot_dev([dev] + _REST_ARGS())

def _REST_ARGS():
    from brain import pc_auto_core as _CAC
    rest = (getattr(_CAC, "_REST", "") or "").strip().split()
    return rest[1:] if rest else []

def iot_voice_home(a):
    t = " ".join(a).lower()
    d = _devs()
    if not d:
        return "🏠 Pehle device add karo: pc iot add lights <urls>"
    words = t.split()
    action = "off" if any(w in words for w in ("band", "off", "bujha", "close")) else "on"
    hit = [n for n in d if n in words or n.rstrip("s") in words]
    if not hit:
        return ("🏠 Samajh nahi aaya kaunsa device. Ye available hain: " + ", ".join(sorted(d)) +
                "\nBolo jaise: 'lights band karo' ya 'fan on karo'")
    outs = [_iot(n, action) for n in hit]
    return "🗣️ Voice Home: " + " | ".join(outs)

def _iot_routine_run(name):
    routines = _jload(ROUTINES_F, {})
    steps = routines.get(name)
    if not steps:
        return f"❌ Routine '{name}' nahi. Banao: pc iot routine set goodmorning lights on|fan on"
    outs = []
    for st in steps:
        parts = st.split()
        if len(parts) >= 2:
            outs.append(_iot(parts[0], parts[1]))
    return f"🌅 Routine '{name}':\n" + "\n".join(outs)

def iot_routine(a):
    a = " ".join(a).split()
    if len(a) >= 2 and a[0] == "set":
        routines = _jload(ROUTINES_F, {})
        routines[a[1]] = [s for s in a[2:] if "|" not in s] or [" ".join(x.split("|")) for x in a[2:]]
        routines[a[1]] = [s for st in a[2:] for s in st.split("|")]
        _jsave(ROUTINES_F, routines)
        return f"🌅 Routine '{a[1]}' save. Chalao: pc iot routine run {a[1]}"
    if len(a) >= 2 and a[0] == "run":
        return _iot_routine_run(a[1])
    return "🏠 Aise likho: pc iot routine set goodmorning lights on | fan on\naur chalao: pc iot routine run goodmorning"

def iot_away(a):
    if a and a[0] in ("off", "band"):
        _mode_off("away")
        return "🏠 Away mode OFF — ghar wapis normal."
    _mode_on("away")
    d = _devs()
    outs = [_iot(n, "off") for n in sorted(d)[:10]]
    return ("🏠 AWAY MODE ON — security mode. Devices off:\n" + "\n".join(outs) +
            "\nWapas aao to: pc away mode off")

def iot_guest(a):
    if a and a[0] in ("off", "band"):
        _mode_off("guest")
        return "🏠 Guest mode OFF."
    _mode_on("guest")
    return "🏠 GUEST MODE ON — mehman ke liye limited control. off: pc guest mode off"

# device-specific thin wrappers
def iot_lights(a): return iot_dev(["lights"] + list(a))
def iot_fan(a):    return iot_dev(["fan"] + list(a))
def iot_ac(a):     return iot_dev(["ac"] + list(a))
def iot_tv(a):     return iot_dev(["tv"] + list(a))
def iot_plug(a):   return iot_dev(["plug"] + list(a))

def iot_lock(a):
    return iot_dev(["lock"] + list(a))

def iot_camera(a):
    d = _devs()
    if "camera" not in d:
        return ("📷 Camera webhook set nahi. Add karo: pc iot add camera <urls>\n"
                "(local RTSP/NVR bridge ke saath ye live feed khol dega)")
    _pc(f"run exe {d['camera'].get('on', '')}")
    return "📷 Camera feed khol raha hoon..."

def _iot_alert(kind, label):
    f = EDIR / "iot_alerts.json"
    d = _jload(f, {})
    d[kind] = True
    _jsave(f, d)
    notify("OKTIMAS IoT", f"{label} alert armed")
    return f"🚨 {label} alert ON — detection par notification milega. (sensor webhook: pc iot add {kind} <urls>)"

def iot_motion():    return _iot_alert("motion", "Motion")
def iot_doorbell():  return _iot_alert("doorbell", "Doorbell")
def iot_water():     return _iot_alert("water", "Water leak")
def iot_gas():       return _iot_alert("gas", "Gas leak")
def iot_fire():      return _iot_alert("fire", "Smoke/Fire")

def iot_energy(a):
    f = EDIR / "energy.json"
    if a and a[0].isdigit():
        _jsave(f, {"last_kwh": a[0], "date": _fmt("%Y-%m-%d")})
        return f"⚡ Energy reading {a[0]} kWh save."
    d = _jload(f, {})
    return ("⚡ Energy: " + (f"{d.get('last_kwh')} kWh ({d.get('date')})" if d else "koi reading nahi — pc energy 240")
            + "\nSmart meter webhook ke saath auto bhi ho sakta hai: pc iot add energy <url>")

def iot_solar(a):
    f = EDIR / "solar.json"
    if a and a[0].isdigit():
        _jsave(f, {"watts": a[0], "date": _fmt("%Y-%m-%d %H:%M")})
        return f"☀️ Solar {a[0]}W save."
    d = _jload(f, {})
    return "☀️ Solar: " + (f"{d.get('watts')}W ({d.get('date')})" if d else "koi reading nahi — pc solar 1200")

def iot_ups(a):
    f = EDIR / "ups.json"
    if a and a[0].isdigit():
        _jsave(f, {"percent": a[0]})
        return f"🔋 UPS {a[0]}% save."
    d = _jload(f, {})
    return "🔋 UPS: " + (f"{d.get('percent')}%" if d else "koi reading nahi — pc ups 85")

def iot_temp(a):
    if a and a[0].isdigit():
        _tadd("templog", [_fmt("%Y-%m-%d %H:%M"), a[0]])
        return f"🌡️ Target {a[0]}°C set — AC webhook ke saath auto adjust hoga."
    rows = _tlist("templog", 5)
    return "🌡️ Temperature log:\n" + ("\n".join(rows) or "koi log nahi — pc temp 24")

# ============================================================
# A6. HEALTH & PERSONAL LIFE EMPIRE (20 powers)
# ============================================================
def h_water(a):
    mins = a[0] if a and a[0].isdigit() else "60"
    _remind_in(mins, "Pani peene ka waqt! 💧")
    _track("water", "1 glass")
    return f"💧 Har {mins} min me pani reminder. Aaj ka glass bhi track ho gaya."

def h_med(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "💊 Aise likho: pc med remind 8 <dawai ka naam>"
    _remind_in(a[0], "Dawai ka waqt: " + " ".join(a[1:]))
    return "💊 Medicine reminder set: " + " ".join(a[1:])

def h_workout(a):
    mins = a[0] if a and a[0].isdigit() else "45"
    _remind_in(mins, "Workout time! 💪")
    _track("workout", f"{mins} min")
    return f"💪 Workout reminder {mins} min baad."

def h_sleep(a):
    q = a[0] if a else "ok"
    _track("sleep", f"quality={q}")
    return f"😴 Sleep logged (quality: {q}). Report: pc track rep sleep"

def h_steps(a):
    n = a[0] if a else "0"
    _track("steps", n)
    return f"👟 {n} steps logged."

def h_calorie(a):
    if not a:
        return "🍽️ Aise likho: pc calorie 500 lunch"
    _track("calories", " ".join(a))
    return "🍽️ Calories logged: " + " ".join(a)

def h_mood(a):
    if not a:
        return "😊 Aise likho: pc mood acha | pc mood tired"
    _track("mood", " ".join(a))
    return "😊 Mood logged: " + " ".join(a)

def h_habit(a):
    if not a:
        return "✅ Aise likho: pc habit exercise | pc habit quran"
    _track("habit", " ".join(a))
    return "✅ Habit tick: " + " ".join(a) + " — streak dekho: pc streak"

def h_prayer(a):
    try:
        from brain.islamic_brain import handle_islamic_command
        out = handle_islamic_command("namaz times", None)
        if out:
            return "🕌 " + str(out)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    _remind_in("30", "Namaz ka waqt ho gaya 🕌")
    return "🕌 Namaz reminder 30 min me. (prayer-times engine online mode me details deta hai)"

def h_quran(a):
    mins = a[0] if a and a[0].isdigit() else "15"
    _remind_in(mins, "Quran/reading ka waqt 📖")
    _track("reading", f"{mins} min")
    return f"📖 Reading reminder {mins} min baad + track."

def h_birthday(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🎂 Aise likho: pc birthday remind 60 Ahmed ka birthday"
    _remind_in(a[0], " ".join(a[1:]))
    return "🎂 Birthday reminder set."

def h_anniv(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "💍 Aise likho: pc anniv remind 120 anniversary"
    _remind_in(a[0], " ".join(a[1:]))
    return "💍 Anniversary reminder set."

def h_bill(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🧾 Aise likho: pc bill remind 100 bijli bill"
    _remind_in(a[0], "Bill ka waqt: " + " ".join(a[1:]))
    _tadd("expense2", [" ".join(a[1:]), "upcoming", "", "bill"])
    return "🧾 Bill reminder set + expense me note."

def h_sub(a):
    a = " ".join(a).split()
    if a and a[0] in ("list", "show"):
        return "📺 Subscriptions:\n" + (_tlist("subs", 20) or "koi nahi — pc sub add <naam> <price> <renewal>")
    if len(a) >= 2 and a[0] == "add":
        _tadd("subs", a[1:])
        return "📺 Subscription add: " + " ".join(a[1:])
    return "📺 Aise likho: pc sub add netflix 1500 25-tarikh | pc sub list"

def h_budget(a):
    if not a:
        rows = _tlist("budget", 30)
        return "💰 Budget:\n" + ("\n".join(rows) or "khali — banao: pc budget income 100000 | pc budget rent 25000")
    _tadd("budget", [_fmt("%Y-%m-%d"), a[0], a[1] if len(a) > 1 else ""])
    return f"💰 Budget entry: {a[0]} {a[1] if len(a) > 1 else ''}"

def h_split(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return "👥 Aise likho: pc split 3000 4 dinner (amount log friends)"
    amt, ppl = float(a[0]), int(a[1])
    each = round(amt / ppl, 2)
    _tadd("expense2", ["split: " + " ".join(a[2:]), str(each), "%d friends" % ppl, ""])
    return f"👥 Total {a[0]} → har dost {each} de ga ({ppl} log)."

def h_shop(a):
    f = EDIR / "shopping.txt"
    if a and a[0] in ("list", "show"):
        return "🛒 Shopping list:\n" + (f.read_text(encoding="utf-8") if f.exists() else "khali")
    if a:
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(" ".join(a) + "\n")
        return "🛒 List me add: " + " ".join(a)
    return "🛒 Aise likho: pc shop add aata doodh anday"

def h_recipe(a):
    q = " ".join(a) if a else ""
    if not q:
        return "🍲 Ingredients likho: pc recipe chicken rice"
    from brain.web_search import search_web_all
    return "🍲 Recipes:\n" + str(search_web_all("easy recipe " + q))[:900]

def h_meal(a):
    days = ["Somwar", "Mangal", "Budh", "Jumerat", "Jumma", "Hafta", "Itwaar"]
    f = EDIR / "meal_plan.txt"
    if a:
        plan = "\n".join(f"{d}: {m}" for d, m in zip(days, a))
    else:
        plan = f.read_text(encoding="utf-8") if f.exists() else ""
        return "🍽️ Week ka meal plan likho (7 meals): pc meal plan daal chawal, biryani, ..."
    f.write_text(plan, encoding="utf-8")
    return "🍽️ Meal plan save:\n" + plan

def h_travel(a):
    t = " ".join(a) if a else ""
    if not t:
        return "✈️ Aise likho: pc travel plan islamabad to hunza"
    try:
        from tools.maps_engine import maps_command
        out = maps_command(f"route {t}")
        if out:
            return "✈️ " + str(out)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return (f"✈️ TRAVEL PLAN — {t}\n1) Tickets/hotel booking check karo\n"
            "2) pc budget me trip expense add karo\n3) pc weather (webpower) route check karo\n"
            "4) Packing list: pc shop add packing items")

# ============================================================
# A7. FREELANCER EMPIRE (20 powers)
# ============================================================
def f_proposal(a):
    t = " ".join(a)
    if not t:
        return "📝 Aise likho: pc proposal make data entry client ke liye"
    try:
        from brain.universal_llm import universal_llm as _U
        body = _U.ask("Ek professional 150-word freelancing proposal likho Roman Urdu/English mix me is job ke liye: " + t + ". Relevant experience + plan + CTA.", json_mode=False)
        if body:
            p = EDIR / f"proposal_{_fmt('%Y%m%d_%H%M')}.txt"
            p.write_text(body, encoding="utf-8")
            return f"📝 Proposal ready: {p.name}\n{body[:500]}"
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    body = (f"PROPOSAL — {t}\n\nDear Client,\nMain {t} me 5+ saal ka experience rakhta hoon. "
            "Mera plan: pehle requirements, phir draft, phir revision, final delivery on time.\n"
            "Shuru karne ke liye ready hoon.\n\nShukriya.")
    p = EDIR / f"proposal_{_fmt('%Y%m%d_%H%M')}.txt"
    p.write_text(body, encoding="utf-8")
    return f"📝 Proposal template ready: {p.name} (LLM polish offline tha)"

def f_portfolio(a):
    if a and a[0] in ("build", "show"):
        items = _tlist("portfolio", 30)
        if not items:
            return "📁 Portfolio khali — add karo: pc portfolio add <project ka naam | link>"
        p = EDIR / "portfolio.docx"
        _docx("Portfolio", [("Projects", [i.split("|")[0].strip() for i in items])], p)
        _pc(f"open {p}")
        return f"📁 Portfolio.docx ban gaya ({len(items)} projects)."
    _tadd("portfolio", ["|".join(a)])
    return "📁 Portfolio me add: " + " ".join(a)

def f_client(a):
    a = " ".join(a).split()
    if a and a[0] == "add":
        _tadd("client2", a[1:])
        return "🤝 Client add: " + " ".join(a[1:])
    if a and a[0] == "find":
        rows = [r for r in _tlist("client2", 100) if a[1].lower() in r.lower()] if len(a) > 1 else []
        return "🤝 Matches:\n" + ("\n".join(rows) or "koi nahi mila")
    return "🤝 Clients:\n" + (_tlist("client2", 20) or "koi nahi — pc client add <naam> <contact> <project>")

def f_invauto(a):
    a = " ".join(a).split()
    if len(a) < 4:
        return "🧾 Aise likho: pc invoice auto <client> <item> <qty> <rate>"
    return _pc(f"invoice {a[0]} {a[1]} {a[2]} {a[3]}")

def f_payremind(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "⏰ Aise likho: pc pay remind 1440 Ali ko payment yaad dilao"
    _remind_in(a[0], " ".join(a[1:]))
    return "⏰ Payment reminder set."

def f_contract(a):
    t = " ".join(a) if a else "Client Project"
    p = EDIR / f"contract_{_fmt('%Y%m%d')}.docx"
    lines = [
        f"CONTRACT — {t}", "",
        "Parties: ____________________  (Freelancer) / ____________________  (Client)",
        "Scope: ______________________________",
        "Deliverables: ______________________",
        "Timeline: ____ days  |  Payment: PKR ________ (50% advance)",
        "Revisions: 2 rounds included.",
        "Signatures: ______________  ______________",
    ]
    _docx("Contract " + t, [("Terms", lines[1:])], p)
    _pc(f"open {p}")
    return f"📄 Contract draft: {p.name}"

def f_timetrack(a):
    a = " ".join(a).split()
    f = EDIR / "timetrack.json"
    d = _jload(f, {})
    if a and a[0] == "start":
        d["start"] = _fmt("%Y-%m-%d %H:%M:%S")
        d["task"] = " ".join(a[1:]) or "kaam"
        _jsave(f, d)
        return f"⏱️ Timer start: {d['task']}. Rokne ke liye: pc time stop"
    if a and a[0] == "stop":
        if "start" not in d:
            return "⏱️ Timer chal hi nahi raha."
        from datetime import datetime as _dt
        mins = int((_dt.now() - _dt.strptime(d["start"], "%Y-%m-%d %H:%M:%S")).total_seconds() / 60)
        _tadd("timelog", [d["task"], f"{mins} min"])
        _jsave(f, {})
        return f"⏱️ {d['task']}: {mins} min log ho gaya."
    rows = _tlist("timelog", 15)
    return "⏱️ Time log:\n" + ("\n".join(rows) or "khali — pc time start <kaam>")

def f_proj(a):
    a = " ".join(a).split()
    if a and a[0] == "add":
        _tadd("proj", a[1:] + ["open"])
        return "📌 Project add: " + " ".join(a[1:])
    if a and a[0] == "done":
        return "📌 Note: pc proj list dekho aur deadline ke saath manage karo — full status edit offline queue me."
    return "📌 Projects:\n" + (_tlist("proj", 20) or "koi nahi — pc proj add <naam> <client> <deadline>")

def f_deadline(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "⏰ Aise likho: pc deadline 120 website deliver karna hai"
    _remind_in(a[0], "DEADLINE: " + " ".join(a[1:]))
    return "⏰ Deadline alert set."

def f_report(a):
    projs = _tlist("proj", 20)
    times = _tlist("timelog", 20)
    p = EDIR / f"client_report_{_fmt('%Y%m%d')}.docx"
    _docx("Weekly Client Report", [("Projects", projs or ["—"]), ("Time logged", times or ["—"])], p)
    _pc(f"open {p}")
    return f"📊 Client report ready: {p.name}"

def f_upwork(a):
    q = " ".join(a) if a else "python automation"
    from brain.web_search import search_web_all
    return "💼 Upwork jobs (" + q + "):\n" + str(search_web_all("site:upwork.com " + q + " job"))[:900]

def f_fiverr(a):
    q = " ".join(a) if a else "logo design"
    from brain.web_search import search_web_all
    return "🟢 Fiverr gigs (" + q + "):\n" + str(search_web_all("site:fiverr.com " + q))[:900]

def f_linkedin(a):
    t = " ".join(a) if a else "connection request"
    _pc(f"queue add linkedin {t}")
    return f"🔗 LinkedIn outreach queue me add. Queue chalao: pc queue run"

def f_followup(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "📧 Aise likho: pc follow up 2880 client@company.com ko yaad dilao"
    _remind_in(a[0], "FOLLOW-UP: " + " ".join(a[1:]))
    return "📧 Follow-up reminder set. Email bhejni ho to: pc mail send"

def f_feedback(a):
    a = " ".join(a).split()
    if a and a[0] == "add":
        _tadd("feedback", a[1:])
        return "⭐ Feedback add."
    rows = _tlist("feedback", 30)
    scores = []
    for r in rows:
        m = re.search(r"(\d+)", r)
        if m:
            scores.append(int(m.group(1)))
    avg = round(sum(scores) / len(scores), 1) if scores else None
    return "⭐ Feedback:\n" + ("\n".join(rows) or "koi nahi — pc feedback add <client> <rating 1-5> <note>") + (f"\n📈 Average rating: {avg}/5" if avg else "")

def f_rate(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return "🧮 Aise likho: pc rate calc 80000 120 20 (monthly-kharcha hours profit%)"
    exp, hrs, prof = float(a[0]), float(a[1]), float(a[2])
    rate = round((exp * (1 + prof / 100)) / hrs, 0)
    return f"🧮 Recommended hourly rate: PKR {rate}/hour (kharcha {a[0]} + {a[2]}% profit ÷ {a[1]} hrs)"

def f_tax(a):
    inc = sum(float(m.group(1)) for r in _tlist("invoice2", 200) for m in [re.search(r"(\d+)", r)] if m)
    return (f"🧾 TAX RECORD (estimates):\nInvoices se income: {inc}\n"
            "Kharche: pc biz dashboard me dekho.\nFiler rate ~15% advance tax estimate: " +
            str(round(inc * 0.15)) + "\n(Asli calculation ke liye apne accountant se confirm karo)")

def f_invoicepdf(a):
    a = " ".join(a).split()
    if len(a) < 4:
        return "🧾 Aise likho: pc invoice pdf <client> <item> <qty> <rate>"
    return _pc(f"invoice {a[0]} {a[1]} {a[2]} {a[3]}")

def f_onboard(a):
    name = " ".join(a) if a else "New Client"
    p = EDIR / f"onboarding_{_fmt('%Y%m%d')}.docx"
    _docx("Client Onboarding — " + name, [("Checklist", [
        "1. Contract + NDA sign karaya?",
        "2. Advance payment received?",
        "3. Communication channel set (email/Slack/WhatsApp)?",
        "4. Requirements document mila?",
        "5. Milestones + deadlines agree?",
        "6. pc client add se record banao",
        "7. pc proj add se project track shuru karo",
    ])], p)
    _pc(f"open {p}")
    return f"✅ Onboarding checklist: {p.name}"

def f_recurring(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return "🔁 Aise likho: pc recurring 10080 weekly report client ko (mins = 7 din)"
    _remind_in(a[0], "RECURRING: " + " ".join(a[1:]))
    return "🔁 Recurring reminder set — har dafa ke baad dobara set karna ho to bolo, main chala dunga."
# ============================================================
# A8. E-COMMERCE EMPIRE (17 naye powers — invoice/order/sales/dashboard core me hain)
# ============================================================
def ec2_product(a):
    a = " ".join(a).split()
    if a and a[0] == "add":
        _tadd("product", a[1:])
        return "📦 Product add: " + " ".join(a[1:])
    if a and a[0] == "find":
        rows = _tlist("product", 200)
        hits = [ln for ln in rows.splitlines() if len(a) > 1 and a[1].lower() in ln.lower()]
        return "🔍 Products:\n" + ("\n".join(hits[:10]) or "kuch nahi mila")
    return "📦 Products:\n" + _tlist("product", 20)

def ec2_pricewatch(a):
    q = " ".join(a) if a else ""
    if not q:
        return "🏷️ Aise likho: pc price watch iphone 15 pakistan"
    from brain.web_power import web_power_command
    return str(web_power_command("price " + q))

def ec2_stockalert(a):
    out = _pc("stock low")
    return "📦 STOCK ALERT check:\n" + out

def ec2_orderproc(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🧾 Aise likho: pc order process <customer> <product>"
    return _pc(f"order add {a[0]} {a[1]}")

def ec2_label(a):
    a = " ".join(a)
    if not a:
        return "🏷️ Aise likho: pc ship label Ali | Lahore | 03001234567 (pipes se)"
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (1000, 600), "white")
    dr = ImageDraw.Draw(img)
    dr.rectangle([20, 20, 980, 580], outline="black", width=4)
    dr.text((50, 50), "SHIP TO:", font=_font(30), fill="black")
    for i, ln in enumerate(a.replace("|", "\n").split("\n")):
        dr.text((50, 120 + i * 60), ln.strip(), font=_font(40), fill="black")
    dr.text((50, 480), "OKTIMAS EXPRESS — " + _fmt("%Y-%m-%d"), font=_font(24), fill="gray")
    out = EDIR / ("label_%d.png" % int(time.time()))
    img.save(out)
    _pc(f"open {out}")
    return f"🏷️ Shipping label: {out}"

def ec2_reply(a):
    q = " ".join(a) if a else ""
    if not q:
        return "💬 Customer ka sawal likho: pc reply delivery kitne din me hoti hai"
    return "💬 CUSTOMER SUPPORT:\n" + _pc(f"support {q}")

def ec2_reviewadd(a):
    a = " ".join(a).split()
    _tadd("review", a)
    return "⭐ Review add: " + " ".join(a)

def ec2_reviewan(a):
    rows = _tlist("review", 200)
    stars = [int(m.group(1)) for r in rows.splitlines() for m in [re.search(r"(\d)", r)] if m]
    if not stars:
        return "📊 Abhi reviews nahi — pc review add <product> <5> <note>"
    pos = sum(1 for s in stars if s >= 4)
    return ("📊 REVIEW ANALYTICS — %d reviews | avg %.1f/5 | %d%% positive\n"
            "Top action: %s" % (len(stars), sum(stars) / len(stars), pos * 100 // len(stars),
                                "Khushi manao 🎉" if pos * 2 > len(stars) else "Quality improve karo"))

def ec2_competitor(a):
    q = " ".join(a) if a else "my product niche"
    from brain.web_search import search_web_all
    return "🕵️ COMPETITOR MONITOR:\n" + str(search_web_all("competitors pricing " + q))[:900]

def ec2_discount(a):
    a = " ".join(a).split()
    f = EDIR / "discounts.json"
    if len(a) >= 2:
        d = _jload(f, {})
        d[a[0]] = {"pct": a[1], "set": _fmt("%Y-%m-%d %H:%M")}
        _jsave(f, d)
        return f"💸 Sale '{a[0]}': {a[1]}% OFF scheduled."
    return "💸 Discounts: " + json.dumps(_jload(f, {}), ensure_ascii=False) or "koi nahi — pc discount eid 25"

def ec2_cart(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🛒 Aise likho: pc cart remind 1440 Ali abandoned cart yaad dilao"
    _remind_in(a[0], " ".join(a[1:]))
    return "🛒 Abandoned-cart follow-up reminder set."

def ec2_desc(a):
    if not a:
        return "✍️ Aise likho: pc desc wireless mouse"
    n = " ".join(a)
    return ("✍️ PRODUCT DESCRIPTION — %s\n\n%s — quality jo dil jeet le! ✨\n"
            "• Premium build, roz ke istemal ke liye perfect\n• Best price in market — value for money\n"
            "• Fast delivery 2-3 din | Easy returns\n• Order karo aaj hi — stock limited!"
            % (n, n.title()))

def ec2_seo(a):
    url = a[0] if a else ""
    if not url.startswith("http"):
        return "🔍 Aise likho: pc listing seo https://apki-shop.com/product"
    from brain.web_power import web_power_command
    return str(web_power_command("seo " + url))

def ec2_sync(a):
    _pc("open https://www.daraz.com")
    return ("🔄 MARKETPLACE SYNC — Daraz khol diya.\n"
            "Amazon/Shopify ke liye: pc open amazon.com | pc open shopify.com\n"
            "(Direct API sync ke liye store credentials chahiye — hote to auto ho jata)")

def ec2_profit(a):
    a = " ".join(a).split()
    if len(a) < 3:
        return "🧮 Aise likho: pc profit 10000 6000 500 (revenue cost fees)"
    rev, cost, fees = float(a[0]), float(a[1]), float(a[2])
    p = rev - cost - fees
    return "🧮 PROFIT: %s (margin %.0f%%) %s" % (p, p * 100 / rev if rev else 0,
                                                 "✅ healthy" if p > 0 else "⚠️ nuksan ho raha hai!")

def ec2_return(a):
    a = " ".join(a).split()
    _tadd("ret", a)
    return "↩️ Return process: " + " ".join(a)

def ec2_supplier(a):
    a = " ".join(a).split()
    if a and a[0] == "add":
        _tadd("supplier", a[1:])
        return "🚚 Supplier add: " + " ".join(a[1:])
    return "🚚 Suppliers:\n" + _tlist("supplier", 20)

def ec2_bulk(a):
    path = a[0] if a else ""
    if not path or not Path(path).exists():
        return "📤 Aise likho: pc bulk upload products.csv (columns: name,price,stock,note)"
    import csv as _csv
    n = 0
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for row in _csv.reader(fh):
            if row and row[0].lower() != "name":
                _tadd("product", row)
                n += 1
    return f"📤 {n} products CSV se upload ho gaye."

# ============================================================
# A10. RESEARCH & DATA EMPIRE (15 powers)
# ============================================================
def r2_deep(a):
    t = " ".join(a) if a else ""
    if not t:
        return "🔬 Topic likho: pc research AI agents in Pakistan"
    from tools.deep_research import research_command
    return str(research_command(t))

def r2_sources(a):
    t = " ".join(a) if a else ""
    if not t:
        return "📚 Topic likho: pc sources quantum computing"
    from brain.web_search import search_web_all
    return "📚 SOURCES:\n" + str(search_web_all(t))[:1200]

def r2_factcheck(a):
    c = " ".join(a) if a else ""
    if not c:
        return "✅ Claim likho: pc factcheck Pakistan population 240 million"
    from brain.web_search import search_web_all
    return ("✅ FACT CHECK — " + c + "\nWeb se evidence:\n" +
            str(search_web_all(c))[:800] + "\n⚠️ Final verdict aap khud sources parh kar karo.")

def r2_clean(a):
    path = a[0] if a else ""
    if not path or not Path(path).exists():
        return "🧹 Aise likho: pc data clean data.csv"
    import csv as _csv
    rows, seen, outn = [], set(), 0
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for r in _csv.reader(fh):
            key = tuple(x.strip().lower() for x in r)
            if key in seen or not any(x.strip() for x in r):
                continue
            seen.add(key)
            rows.append(r)
    out = path.rsplit(".", 1)[0] + "_clean.csv"
    with open(out, "w", encoding="utf-8", newline="") as fh:
        _csv.writer(fh).writerows(rows)
    return f"🧹 Clean: {out} ({len(rows)} rows bachi, duplicates/khali hataye)"

def r2_merge(a):
    if len(a) < 2 or not all(Path(x).exists() for x in a[:2]):
        return "🔗 Aise likho: pc data merge file1.csv file2.csv"
    import csv as _csv
    out = "merged_%d.csv" % int(time.time())
    n = 0
    with open(out, "w", encoding="utf-8", newline="") as fo:
        w = _csv.writer(fo)
        for p in a:
            with open(p, encoding="utf-8-sig", newline="") as fh:
                for r in _csv.reader(fh):
                    w.writerow(r)
                    n += 1
    return f"🔗 Merged {n} rows → {out}"

def r2_anon(a):
    path = a[0] if a else ""
    if not path or not Path(path).exists():
        return "🕵️ Aise likho: pc anonymize data.csv"
    txt = Path(path).read_text(encoding="utf-8-sig", errors="ignore")
    txt = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", txt)
    txt = re.sub(r"(\+92|0)?3\d{2}[- ]?\d{7}", "[PHONE]", txt)
    txt = re.sub(r"\b\d{13}\b", "[CNIC]", txt)
    out = path.rsplit(".", 1)[0] + "_anon.csv"
    Path(out).write_text(txt, encoding="utf-8")
    return f"🕵️ Anonymized → {out} (emails/phones/CNIC masked)"

def r2_survey(a):
    path = a[0] if a else ""
    if not path or not Path(path).exists():
        return "📊 Aise likho: pc survey results.csv age se group karo"
    from tools.data_analyst import analyst_command
    return str(analyst_command("analyze " + path))

_SENT_LEX = {
    "pos": ("acha", "behtareen", "shukriya", "love", "great", "good", "best", "zabardast", "excellent", "happy"),
    "neg": ("kharab", "bura", "ghalat", "hate", "bad", "worst", "slow", "problem", "complaint", "tang"),
}

def r2_sentiment(a):
    t = " ".join(a).lower() if a else ""
    if not t:
        return "💬 Text likho: pc sentiment ye product zabardast hai"
    p = sum(1 for w in _SENT_LEX["pos"] if w in t)
    n = sum(1 for w in _SENT_LEX["neg"] if w in t)
    mood = "😊 POSITIVE" if p > n else ("😞 NEGATIVE" if n > p else "😐 NEUTRAL")
    return f"💬 SENTIMENT: {mood} (pos {p} / neg {n})"

def r2_trends(a):
    q = " ".join(a) if a else "technology"
    from brain.web_search import search_news
    txt = str(search_news(q)).lower()
    words = [w for w in re.findall(r"[a-z]{4,}", txt) if w not in ("http", "https", "title", "link", "snippet")]
    from collections import Counter
    top = Counter(words).most_common(10)
    return "📈 TRENDS ('" + q + "'):\n" + "\n".join(f"• {w} ({c}x)" for w, c in top)

def r2_kw(a):
    q = " ".join(a) if a else ""
    if not q:
        return "🔑 Topic likho: pc keyword online grocery pakistan"
    from brain.web_power import web_power_command
    return str(web_power_command("keyword " + q))

def r2_comp(a):
    q = " ".join(a) if a else ""
    if not q:
        return "🏢 Competitor likho: pc comp research daraz.pk"
    from brain.web_search import search_web_all
    return "🏢 COMPETITOR RESEARCH:\n" + str(search_web_all(q + " review pricing features"))[:1000]

def r2_market(a):
    t = " ".join(a) if a else "market"
    from brain.web_search import search_web_all
    raw = str(search_web_all(t + " market size growth report"))[:1500]
    p = EDIR / ("market_%d.docx" % int(time.time()))
    _docx("Market Report — " + t, [("Overview", [t + " ka market analysis"]),
                                   ("Findings", raw.split("\n")[:20])], p)
    _pc(f"open {p}")
    return f"📊 Market report ready: {p.name}"

def r2_pricehist(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "📉 Aise likho: pc price history gold 250000 (naam + aaj ka rate)"
    _tadd("pricehist", [a[0], a[1], "", ""])
    rows = _tlist("pricehist", 10)
    hits = [ln for ln in rows.splitlines() if a[0].lower() in ln.lower()]
    return "📉 " + a[0] + " history:\n" + ("\n".join(hits[:8]) or "pehli entry")

def r2_newsmon(a):
    if len(a) < 2:
        return "📰 Aise likho: pc news monitor https://bbc.com/news mynews"
    from brain.web_power import web_power_command
    return str(web_power_command(f"watch {a[0]} {a[1]}"))

def r2_report(a):
    t = " ".join(a) if a else "Research"
    from brain.web_search import search_web_all
    raw = str(search_web_all(t))[:2000]
    p = EDIR / ("research_%d.docx" % int(time.time()))
    _docx("Research Report — " + t, [("Summary", [t]), ("Collected Data", raw.split("\n")[:25])], p)
    _pc(f"open {p}")
    return f"📝 Research report: {p.name}"

# ============================================================
# A11. LOCAL AI & PRIVACY EMPIRE (15 powers)
# ============================================================
def p_local(a):
    _mode_on("offline_ai")
    return ("🧠 LOCAL AI MODE ON — ab bhi kaam kare ga:\n"
            "• STT: faster-whisper (local)\n• TTS: Windows voices (local)\n• OCR: local engine\n"
            "• Tools: 1,530+ me se 1,350+ zero-LLM chalte hain\n• LLM content-generation wale tools hi cloud mangte hain")

def p_localllm(a):
    if a and a[0] == "off":
        _mode_off("offline_ai")
        return "🌐 Offline mode OFF — LLM providers wapis live."
    try:
        from brain.universal_llm import universal_llm as _U
        provs = getattr(_U, "providers", None) or getattr(_U, "keys", {}) or {}
        n = len(provs) if hasattr(provs, "__len__") else "?"
    except Exception as _e:
        n = "?"
    return ("🦙 LOCAL LLM: .env me %s providers configured hain.\n"
            "Poora offline ke liye Ollama install karo (ollama.ai) — main Ollama ko "
            "priority provider bana dunga. abhi: pc local llm off se wapis online." % n)

def _priv_flag(label, key, on=True):
    m = _modes()
    if on:
        _mode_on(key)
    else:
        _mode_off(key)
    return f"🔒 {label}: {'ON' if on else 'OFF'}"

def p_private(a):
    return _priv_flag("PRIVATE MODE — data sirf isi PC par", "private")

def p_nocloud(a):
    return _priv_flag("NO-CLOUD AUTOMATION — sab kuch local", "nocloud")

def p_localvoice(a):
    return ("🎤 LOCAL VOICE: faster-whisper local chalta hai — audio PC se bahar nahi jata. "
            "Test: pc stt <audio-file>")

def p_localocr(a):
    return ("👁️ LOCAL OCR: local engine ready. Test: pc ocr screen | pc read screen")

def p_localimg(a):
    return ("🖼️ LOCAL IMAGE AI: image recognition local mode me chal sakti hai. "
            "Image GENERATION cloud mangta hai (pc image <prompt>).")

def p_encrypt(a):
    a = " ".join(a).split()
    if len(a) < 2 or not Path(a[0]).exists():
        return "🔐 Aise likho: pc encrypt file.txt merapa55"
    src, pw = Path(a[0]), a[1]
    data = src.read_bytes()
    key = hashlib.sha256(pw.encode()).digest()
    enc = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
    out = src.with_suffix(src.suffix + ".okt")
    out.write_bytes(enc)
    return f"🔐 Encrypted → {out.name} (decrypt: pc decrypt {out} {pw}) — password kabhi bhoolna nahi!"

def p_decrypt(a):
    a = " ".join(a).split()
    if len(a) < 2 or not Path(a[0]).exists():
        return "🔓 Aise likho: pc decrypt file.txt.okt merapa55"
    src, pw = Path(a[0]), a[1]
    data = src.read_bytes()
    key = hashlib.sha256(pw.encode()).digest()
    dec = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
    out = src.with_suffix("") if src.suffix == ".okt" else src.with_suffix(".dec")
    out.write_bytes(dec)
    return f"🔓 Decrypted → {out}"

def p_airgap(a):
    return _priv_flag("AIR-GAPPED MODE — sirf offline kaam (internet khud band na karo)", "airgap")

def p_privdash(a):
    m = _modes()
    p = EDIR / "privacy_dashboard.html"
    rows = "".join(f"<tr><td>{k}</td><td>{'🟢 ON' if v else '⚪ OFF'}</td></tr>" for k, v in sorted(m.items()))
    p.write_text("<html><head><meta charset='utf-8'><title>OKTIMAS Privacy</title></head>"
                 "<body style='font-family:sans-serif;background:#111;color:#eee;padding:30px'>"
                 "<h1>🔒 OKTIMAS Privacy Dashboard</h1><table border=1 cellpadding=8 style='border-collapse:collapse'>"
                 f"<tr><th>Mode</th><th>Status</th></tr>{rows}</table>"
                 "<p>Jo tools data bahar bhejte hain wo LLM-content tools hain; baaki 800+ local hain.</p></body></html>",
                 encoding="utf-8")
    _pc(f"open {p}")
    return f"🔒 Privacy dashboard: {p}"

def p_datadel(a):
    n = 0
    for f in (EDIR / "history.jsonl", DB2, MODES_F):
        if Path(f).exists():
            Path(f).unlink()
            n += 1
    return f"🗑️ Local empire data delete ({n} files). Fresh start!"

def p_consent(a):
    a = " ".join(a).split()
    f = EDIR / "consent.json"
    if a and a[0] in ("list", "show"):
        return "📜 Consent ledger:\n" + json.dumps(_jload(f, {}), ensure_ascii=False, indent=1)
    if len(a) >= 2 and a[0] == "grant":
        d = _jload(f, {})
        d[a[1]] = {"granted": _fmt("%Y-%m-%d %H:%M")}
        _jsave(f, d)
        return f"📜 Consent granted: {a[1]}"
    return "📜 Aise likho: pc consent grant <permission> | pc consent list"

def p_modelswitch(a):
    size = a[0] if a else "status"
    return ("🧠 MODEL SWITCHER — providers .env se aate hain:\n"
            "• chhota/fast: groq (llama-3.1-8b-instant)\n• bara/smart: deepseek / gemini\n"
            "Abhi: '" + size + "' — routing automatic hai (universal_llm health scoring).")

def p_gpuopt(a):
    try:
        import torch
        ok = torch.cuda.is_available()
        name = torch.cuda.get_device_name(0) if ok else "CPU"
    except Exception as _e:
        ok, name = False, "torch nahi / CPU"
    return f"⚡ GPU: {'✅ ' + name if ok else '⚠️ ' + name} — whisper/STT waise bhi CPU-efficient chalta hai."

def p_batsaver(a):
    _ps("powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e")
    return "🔋 Battery Saver: Balanced plan ON + tips: brightness kam (pc brightness 40), background apps band."

# ============================================================
# A12. POWER USER EMPIRE (20 powers)
# ============================================================
def u_cmdcreate(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🧑‍💻 Aise likho: pc cmd create salam hello duniya"
    al, phrase = a[0].lower(), " ".join(a[1:])
    d = _jload(ALIASES_F, {})
    d[al] = phrase
    _jsave(ALIASES_F, d)
    fn = lambda aa, _p=phrase: _pc(_p)
    EMPIRE2_COMMANDS[al] = fn
    PA = _PA()
    PA.COMMANDS[al] = fn
    return f"🧑‍💻 Command ban gaya: 'pc {al}' → {phrase} (chala ke dekho!)"

def u_cmdlist(a):
    d = _jload(ALIASES_F, {})
    return "🧑‍💻 Custom commands:\n" + ("\n".join(f"• pc {k} → {v}" for k, v in d.items()) or "koi nahi — pc cmd create <naam> <kaam>")

def u_toolbuild(a):
    name = re.sub(r"\W+", "_", a[0] if a else "my_tool").lower()
    p = SCRIPTS_D / (name + ".py")
    if not p.exists():
        p.write_text("# -*- coding: utf-8 -*-\n# OKTIMAS custom tool — apna code yahan likho\n"
                     "def run(a=None):\n    return 'Meri tool chal gayi!'\n", encoding="utf-8")
    _pc(f"open {p.parent}")
    return f"🛠️ Tool scaffold: {p} (def run(a) likho, phir: pc tool run {name})"

def u_toolrun(a):
    if not a:
        return "▶️ Aise likho: pc tool run my_tool"
    p = SCRIPTS_D / (a[0].rstrip(".py") + ".py")
    if not p.exists():
        return "❌ Tool nahi mila: " + str(p) + " (pehle: pc tool build " + a[0] + ")"
    return _pc(f"run py {p}")

def u_plugin(a):
    a = " ".join(a).split()
    f = EDIR / "plugins.json"
    if a and a[0] in ("list", "show"):
        return "🔌 Plugins:\n" + json.dumps(_jload(f, {}), ensure_ascii=False)
    if a and a[0] == "install":
        a = a[1:]
    if a:
        d = _jload(f, {})
        d[a[0]] = {"installed": _fmt("%Y-%m-%d")}
        _jsave(f, d)
        return f"🔌 Plugin '{a[0]}' registry me. (plugin package .py file scripts folder me rakho)"
    return "🔌 Aise likho: pc plugin install <naam> | pc plugin list"

def u_extension(a):
    f = EDIR / "extensions.json"
    d = _jload(f, {})
    d[" ".join(a) if a else "unnamed"] = _fmt("%Y-%m-%d")
    _jsave(f, d)
    return "🧩 Extension registered: " + (" ".join(a) or "unnamed")

def u_theme(a):
    t = " ".join(a) if a else "dark"
    _jsave(EDIR / "theme.json", {"theme": t})
    return f"🎨 Theme set: {t} (dark | light | ocean | empire)"

def u_mydashboard(a):
    p = EDIR / "my_dashboard.html"
    p.write_text("<html><head><meta charset='utf-8'><title>My OKTIMAS</title></head>"
                 "<body style='font-family:sans-serif;background:#0d1117;color:#eee;padding:40px'>"
                 "<h1>👑 Meri Dashboard</h1><p>Custom control panel — HTML edit karo: "
                 + str(p) + "</p></body></html>", encoding="utf-8")
    _pc(f"open {p}")
    return "🖥️ Custom dashboard khul gaya."

def u_trigger(a):
    f = EDIR / "triggers2.json"
    if len(a) < 2:
        return "⚡ Aise likho: pc trigger add jab usb lage to backup chalao"
    d = _jload(f, {})
    d[" ".join(a)] = {"set": _fmt("%Y-%m-%d %H:%M")}
    _jsave(f, d)
    return "⚡ Trigger registered (rule-based execution roadmap me active hoga):\n  " + " ".join(a)

def u_persona(a):
    p = " ".join(a) if a else ""
    if not p:
        return "🎭 Aise likho: pc persona set ek friendly ustad jaise bolo"
    _jsave(EDIR / "persona.json", {"persona": p})
    return "🎭 AI persona set: " + p

def u_voiceset(a):
    try:
        from tools.tts_fallback import list_voices
        return "🔊 Available voices:\n" + str(list_voices())
    except Exception as e:
        return "❌ " + str(e)[:120]

def u_shortcut(a):
    if not a:
        return "⌨️ Aise likho: pc shortcut ctrl+alt+t notepad kholo"
    return _pc("hotkey " + " ".join(a))

def u_scriptsave(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "💾 Aise likho: pc script save cleaner print('saf')"
    name = a[0]
    p = SCRIPTS_D / (name if name.endswith(".py") else name + ".py")
    p.write_text(" ".join(a[1:]), encoding="utf-8")
    return f"💾 Script saved: {p} — chalao: pc script run {p.name}"

def u_scriptrun(a):
    if not a:
        return "▶️ Aise likho: pc script run cleaner.py"
    p = SCRIPTS_D / a[0]
    if not p.exists():
        return "❌ Script nahi: " + str(p)
    return _pc(f"run py {p}")

def u_snippet(a):
    a = " ".join(a).split()
    if a and a[0] == "add":
        _tadd("snippet", a[1:])
        return "📦 Snippet add."
    return "📦 Snippets:\n" + _tlist("snippet", 15)

def u_apitest(a):
    url = a[0] if a else ""
    if not url.startswith("http"):
        return "🧪 Aise likho: pc api test https://api.github.com"
    import urllib.request
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return f"🧪 API {url}\nStatus: {r.status} | Time: {time.time()-t0:.2f}s"
    except Exception as e:
        return f"❌ API fail ({time.time()-t0:.2f}s): {str(e)[:150]}"

def u_webhook(a):
    f = EDIR / "webhooks.json"
    if not a:
        return "🪝 Webhooks:\n" + json.dumps(_jload(f, {}), ensure_ascii=False)
    d = _jload(f, {})
    d[" ".join(a)] = _fmt("%Y-%m-%d %H:%M")
    _jsave(f, d)
    return "🪝 Webhook registered: " + " ".join(a)

def u_debug(a):
    h = EDIR / "history.jsonl"
    if not h.exists():
        return "🐞 Abhi koi history nahi."
    lines = h.read_text(encoding="utf-8").strip().splitlines()[-10:]
    return "🐞 LAST 10 STEPS:\n" + "\n".join(lines)

def u_dryrun(a):
    t = " ".join(a) if a else "command"
    return ("🧪 DRY RUN — kuch change NAHI hoga:\n  '" + t + "' chalane par: tool dispatch hoga, "
            "danger ho to confirmation ayegi, result output me ayega.\nReal chalane ke liye bina 'dry run' likho.")

def u_simulate(a):
    return ("🎬 SIMULATION MODE — scenario test (safe): " + (" ".join(a) or "-") +
            "\nActual execution ke liye normal command likho. Ye preview hai.")

def u_profile(a):
    t0 = time.time()
    _pc("cpu")
    t1 = time.time() - t0
    t0 = time.time()
    _pc("battery")
    t2 = time.time() - t0
    return f"⏱️ PROFILE: pc cpu → {t1:.2f}s | pc battery → {t2:.2f}s | total engine overhead dekho."

def u_export(a):
    import zipfile
    out = Path.home() / "Desktop" / ("oktimas_export_%s.zip" % _fmt("%Y%m%d"))
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in EDIR.rglob("*"):
            if f.is_file() and "history" not in f.name:
                z.write(f, f.relative_to(EDIR))
                n += 1
    return f"📦 Export: {n} files → {out} (naye PC par: pc import all <zip>)"

def u_import(a):
    if not a or not Path(a[0]).exists():
        return "📥 Aise likho: pc import all oktimas_export_20261021.zip"
    import zipfile
    with zipfile.ZipFile(a[0]) as z:
        z.extractall(EDIR)
    return f"📥 Import complete → {EDIR}"

# ============================================================
# A13. COMMUNICATION EMPIRE (15 powers)
# ============================================================
def cm_inbox(a):
    from brain.comm_layer import inbox_command
    return str(inbox_command("inbox" if not a else "inbox " + " ".join(a)))

def cm_smartreply(a):
    t = " ".join(a) if a else ""
    if not t:
        return "💬 Message likho: pc smart reply kab milenge files?"
    from brain.comm_layer import score_message
    sc = score_message(t)
    if "meeting" in t.lower() or "milen" in t.lower():
        return "💬 SMART REPLY: \"Ji bilkul! Kal shaam 5 baje meeting kar lete hain. 🤝\""
    if "price" in t.lower() or "rate" in t.lower():
        return "💬 SMART REPLY: \"Rate hamari latest list ke mutabiq hai — details bhej doon?\""
    return f"💬 SMART REPLY: \"Received, shukriya! Jald update deta hoon.\" (priority score: {sc})"

def cm_translate(a):
    m = re.match(r"(.*?)\s+to\s+(\S+)$", " ".join(a), re.I | re.S) if a else None
    if not m:
        return "🌍 Aise likho: pc translate kaise ho aap to english"
    from brain.web_power import web_power_command
    return str(web_power_command(f"translate {m.group(1)} to {m.group(2)}"))

def cm_tone(a):
    t = " ".join(a)
    m = re.match(r"(.*?)\s+(formal|friendly|angry|polite)$", t, re.I)
    if not m:
        return "🎭 Aise likho: pc tone ye kaam jaldi karo formal"
    body, tone = m.group(1), m.group(2).lower()
    try:
        from brain.universal_llm import universal_llm as _U
        out = _U.ask(f"Ye message {tone} tone me do (Roman Urdu): {body}", json_mode=False)
        if out:
            return "🎭 " + tone.upper() + ": " + str(out)[:400]
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    fixed = {"formal": "Maherbani hogi agar ye kaam jald mukammal kiya jaye.",
             "friendly": "Yaar ye kaam jaldi kar do please 😊",
             "polite": "Agar mumkin ho to ye kaam jald kar dena, shukriya!",
             "angry": "Ye kaam ABHI karo! Bohot delay ho gaya hai!"}
    return "🎭 " + tone.upper() + ": " + fixed.get(tone, body)

def cm_schedule(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "⏰ Aise likho: pc msg schedule 60 Ali ko good morning"
    _remind_in(a[0], "MESSAGE BHEJO: " + " ".join(a[1:]))
    return "⏰ Message scheduled reminder set."

def cm_bulk(a):
    return "📤 BULK MESSAGING:\n" + _pc("mail bulk " + " ".join(a))

def cm_contacts(a):
    from brain.web_power import web_power_command
    return str(web_power_command("contacts" + (" " + " ".join(a) if a else "")))

def cm_calllog(a):
    a = " ".join(a).split()
    if a and a[0] == "add":
        _tadd("calllog", a[1:])
        return "📞 Call log add."
    return "📞 Call log:\n" + _tlist("calllog", 15)

def cm_meetnotes(a):
    path = a[0] if a else ""
    if not path or not Path(path).exists():
        return "📝 Meeting audio do: pc meeting notes meeting.mp3"
    txt = _hear(path)
    from brain.comm_layer import extract_actions
    acts = str(extract_actions(txt))
    return f"📝 MEETING NOTES:\n--- Transcript ---\n{txt[:600]}\n--- Action Items ---\n{acts[:400]}"

def cm_actions(a):
    t = " ".join(a) if a else ""
    if not t:
        return "📌 Text do: pc actions Ali report bheje ga, Sana call kare gi"
    from brain.comm_layer import extract_actions
    return "📌 ACTION ITEMS:\n" + str(extract_actions(t))

def cm_followup(a):
    a = " ".join(a).split()
    if len(a) < 2:
        return "🔔 Aise likho: pc followup 1440 Ali ko yaad dilao"
    _remind_in(a[0], " ".join(a[1:]))
    return "🔔 Follow-up set."

def cm_spam(a):
    return "🚫 SPAM FILTER:\n" + _pc("mail spamclean")

def cm_alert(a):
    t = " ".join(a) if a else ""
    if not t:
        return "❗ Message do: pc alert check ye zaroori hai"
    from brain.comm_layer import score_message
    sc = score_message(t)
    try:
        num = int(re.search(r"\d+", str(sc)).group())
    except Exception as _e:
        num = 50
    if num >= 70:
        notify("OKTIMAS — IMPORTANT", t[:80])
    return f"❗ Importance: {sc} {'→ notification dikha diya 🔔' if num >= 70 else '→ normal inbox'}"

def cm_vtrans(a):
    path = a[0] if a else ""
    if not path or not Path(path).exists():
        return "🎙️ Audio file do: pc voice transcribe voicenote.mp3"
    return "🎙️ TRANSCRIPT:\n" + _hear(path)

def cm_vreply(a):
    t = " ".join(a) if a else "Ji bilkul, main ne kaam kar diya hai."
    p = _say(t)
    _pc(f"open {p}")
    return f"🔊 Voice reply ready: {p}"
# ============================================================
# A9. INDUSTRY EXTRA (court date + insurance claim)
# ============================================================
def r_court(a):
    a = " ".join(a).split()
    if a and a[0] == "add" and len(a) > 2:
        _tadd("legal", a[1:])
        _remind_in("1440", "COURT DATE: " + " ".join(a[1:3]))
        return "⚖️ Case add + date reminder set: " + " ".join(a[1:])
    return "⚖️ Cases:\n" + _tlist("legal", 15)

# ============================================================
# A14. LIFE OPERATING SYSTEM (15 powers)
# ============================================================
_LO_ROUTINES = {
    "morning": [("volume", "50"), ("brightness", "70"),
                ("notify", "Assalam-o-alaikum Hassan Bhai! Naya din, naya empire")],
    "work": [("open", "notepad"), ("notify", "Work mode — deep kaam ka waqt")],
    "evening": [("brightness", "45"), ("volume", "30"), ("notify", "Evening mode — aankhon ka aaram")],
    "night": [("brightness", "30"), ("notify", "Night mode — backup + shutdown yaad dilate hain")],
}

def lo_routine(a):
    name = (a[0] if a else "morning").lower()
    steps = _LO_ROUTINES.get(name)
    if not steps:
        return "📅 Routines: " + ", ".join(_LO_ROUTINES) + " — pc routine morning"
    for cmd, arg in steps:
        _pc(f"{cmd} {arg}" if arg else cmd)
    _track("routine", name)
    return f"📅 {name.upper()} ROUTINE chal gaya ({len(steps)} steps)."

def lo_review(a):
    kind = a[0] if a else "weekly"
    kinds = {"weekly": 7, "monthly": 30}
    days = kinds.get(kind, 7)
    con = _db2()
    con.execute("CREATE TABLE IF NOT EXISTS track (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, val TEXT, ts TEXT)")
    rows = con.execute("SELECT kind, COUNT(*) FROM track WHERE ts >= datetime('now', ?) GROUP BY kind",
                       (f"-{days} day",)).fetchall()
    con.close()
    p = EDIR / ("review_%s_%d.docx" % (kind, int(time.time())))
    _docx(("%s Review" % kind).capitalize(),
          [("Activity Summary", [f"{k}: {c} entries" for k, c in rows] or ["Koi activity nahi"]),
           ("Next Steps", ["Jo acha chala — repeat karo", "Jo slow tha — automate karo"])], p)
    _pc(f"open {p}")
    return f"📅 {kind.upper()} REVIEW ready: {p.name} ({sum(c for _, c in rows)} activities)"

def lo_goal(a):
    a = " ".join(a).split()
    if a and a[0] == "add":
        _tadd("goal2", a[1:] + ["0%"])
        return "🎯 Goal add: " + " ".join(a[1:])
    if a and a[0] == "done":
        return "🎯 Progress update ke liye: pc goal add me done likho — full editing offline queue me."
    return "🎯 Goals:\n" + _tlist("goal2", 15)

def lo_streak(a):
    kind = a[0] if a else "habit"
    return _trackrep(kind)

def lo_focus(a):
    mins = int(a[0]) if a and a[0].isdigit() else 25
    _mode_on("focus")
    def _done():
        notify("OKTIMAS Focus", f"{mins} min focus session mukammal! Break lo ☕")
        _mode_off("focus")
    t = threading.Timer(mins * 60, _done)
    t.daemon = True
    t.start()
    return f"🎯 FOCUS SESSION start ({mins} min). Khatam hone par notification milega. Break: pc break"

def lo_break(a):
    _remind_in("45", "Break ka waqt! Uth kar 5 min chalo ☕")
    return "☕ Break reminder 45 min baad."

def lo_eye(a):
    _remind_in("20", "20-20-20: 20 feet door 20 second dekho 👀")
    return "👀 Eye rest reminder 20 min baad."

def lo_posture(a):
    _remind_in("60", "Posture check — seedhe baitho, kamar seedhi 🪑")
    return "🪑 Posture alert 1 ghante baad."

def lo_detox(a):
    if a and a[0] in ("off", "band"):
        _mode_off("detox")
        return "📵 Digital detox OFF."
    _mode_on("detox")
    return ("📵 DIGITAL DETOX ON — social media kam karo:\n" +
            "• pc distraction block (focus mode)\n• pc app block <app>\n"
            "• Screen time dekho: pc screen time")

def lo_screentime(a):
    return "⏳ SCREEN TIME:\n" + _pc("app usage")

def lo_dashboard(a):
    con = _db2()
    con.execute("CREATE TABLE IF NOT EXISTS track (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, val TEXT, ts TEXT)")
    kinds = con.execute("SELECT kind, COUNT(*) FROM track GROUP BY kind ORDER BY COUNT(*) DESC").fetchall()
    con.close()
    rows = "".join(f"<tr><td>{k}</td><td>{c}</td></tr>" for k, c in kinds)
    p = EDIR / "life_dashboard.html"
    p.write_text("<html><head><meta charset='utf-8'><title>OKTIMAS Life OS</title></head>"
                 "<body style='font-family:sans-serif;background:#101820;color:#eee;padding:40px'>"
                 "<h1>📅 OKTIMAS Life Dashboard</h1><h3>Health • Work • Money • Goals</h3>"
                 "<table border=1 cellpadding=8 style='border-collapse:collapse'><tr><th>Tracker</th><th>Entries</th></tr>"
                 + rows + "</table><p>Trackers: water/sleep/mood/habit/steps/game/routine — sab ek jagah.</p></body></html>",
                 encoding="utf-8")
    _pc(f"open {p}")
    return f"📅 Life dashboard: {p}"

# ============================================================
# A15. INDUSTRIAL & HARDWARE EMPIRE (15 powers)
# ============================================================
def in_print(a):
    out = _ps("Get-Printer | Select-Object Name,PrinterStatus | Format-Table -AutoSize")
    if a and a[0] == "test":
        _ps("(New-Object -ComObject WScript.Network).SetDefaultPrinter($null)" if False else
            "Get-CimInstance Win32_Printer | Invoke-CimMethod -MethodName PrintTestPage")
        return "🖨️ Test page bhej di default printer ko."
    return "🖨️ PRINTERS:\n" + str(out)[:700]

def in_scan(a):
    try:
        os.startfile("scan:")
        return "📄 Windows Scan app khul gaya. Scan ke baad: pc ocr <file> (text nikalne ke liye)"
    except Exception as _e:
        return "📄 Scan app nahi khula. Printer ka scanner software use karo, phir: pc ocr <file>"

_USB = {"on": False, "task": "", "known": set(), "thr": None}

def _usb_loop():
    while _USB["on"]:
        try:
            out = os.popen("wmic logicaldisk get name").read()
            drives = {ln.strip() for ln in out.splitlines() if re.match(r"^[A-Z]:$", ln.strip())}
            new = drives - _USB["known"]
            if _USB["known"] and new and _USB["task"]:
                for d in new:
                    _pc(_USB["task"].replace("{drive}", d))
                    notify("OKTIMAS USB", f"{d} laga — task chala diya")
            _USB["known"] = drives
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        time.sleep(5)

def in_usb(a):
    a = " ".join(a).split()
    if a and a[0] == "stop":
        _USB["on"] = False
        return "🔌 USB watcher band."
    if len(a) >= 2 and a[0] == "task":
        _USB["task"] = " ".join(a[1:])
        if not _USB["on"]:
            _USB["on"] = True
            _USB["known"] = set()
            _USB["thr"] = threading.Thread(target=_usb_loop, daemon=True)
            _USB["thr"].start()
        return f"🔌 USB watcher ON — naya drive lagne par: '{_USB['task']}' chalega. ({{drive}} = drive letter)"
    if a and a[0] == "status":
        return f"🔌 USB watcher: {'ON — task: ' + _USB['task'] if _USB['on'] else 'OFF'}"
    return "🔌 Aise likho: pc usb task backup karo {drive} | pc usb status | pc usb task stop"

def in_backup(a):
    if len(a) < 2:
        return "💾 Aise likho: pc ext backup D:\\MyFiles E:\\Backup (source dest)"
    src, dst = a[0], a[1]
    out = _ps(f"robocopy \"{src}\" \"{dst}\" /MIR /R:1 /W:1 /NFL /NDL")
    lines = [ln for ln in str(out).splitlines() if re.search(r"(Files|Dirs)\s*:", ln)]
    return "💾 EXTERNAL BACKUP (robocopy mirror):\n" + ("\n".join(lines[:6]) or str(out)[:300])

def in_camera(a):
    src = Path(a[0]) if a and Path(a[0]).exists() else None
    if not src:
        return "📷 Aise likho: pc cam import E:\\DCIM (camera files organize)"
    dest = Path.home() / "Pictures" / "OKTIMAS" / _fmt("%Y-%m-%d")
    dest.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in src.rglob("*"):
        if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".mp4", ".mov"):
            d = dest / (_fmt("%H%M%S_") + f.name)
            f.rename(d)
            n += 1
    return f"📷 {n} files import + date-wise organize → {dest}"

def in_mic(a):
    out = _ps("Get-CimInstance Win32_SoundDevice | Select-Object Name,Status | Format-Table -AutoSize")
    return "🎙️ AUDIO DEVICES:\n" + str(out)[:500]

def in_speaker(a):
    return "🔊 Speaker control:\n" + _pc("volume " + (a[0] if a else "50"))

def in_bt(a):
    out = _ps("Get-PnpDevice -Class Bluetooth -Status OK | Select-Object FriendlyName | Format-Table -AutoSize")
    return "🔵 BLUETOOTH DEVICES:\n" + str(out)[:500]

def in_dualmon(a):
    mode = {"clone": "/clone", "extend": "/extend", "internal": "/internal", "external": "/external"}.get(
        a[0] if a else "extend", "/extend")
    _ps(f"displayswitch {mode}")
    return f"🖥️ Display mode: {mode.strip('/').upper()}"

def in_kvm(a):
    return ("🖥️ KVM: do PCs ke liye shortcuts set karo:\n"
            "• pc hotkey ctrl+alt+1 <pc2-ka-task>\n• Synergy/Barrier software ke saath full KVM banta hai\n"
            "(Hardware KVM switch best hai — software se input safely route karna risky hai)")

def in_pi(a):
    if len(a) < 2:
        return "🥧 Aise likho: pc raspberry 192.168.1.5 reboot (SSH chahiye network me)"
    try:
        import subprocess
        r = subprocess.run(["ssh", "-o", "ConnectTimeout=5", "pi@" + a[0], " ".join(a[1:])],
                           capture_output=True, text=True, timeout=15)
        return f"🥧 RASPBERRY ({a[0]}):\n{r.stdout[:500] or r.stderr[:300]}"
    except Exception as e:
        return f"❌ SSH fail: {str(e)[:150]} — pi reachable hai? ssh enabled?"

def in_arduino(a):
    try:
        import serial
        from serial.tools import list_ports
        ports = [p.device for p in list_ports.comports()]
        if not a or a[0] in ("list", "ports"):
            return "🔧 COM ports: " + (", ".join(ports) or "koi nahi")
        if len(a) >= 2:
            with serial.Serial(ports[0] if not a[0].upper().startswith("COM") else a[0], 9600, timeout=2) as s:
                s.write((" ".join(a[1:]) + "\n").encode())
                return f"🔧 Arduino ({a[0]}) ko bhej diya: {' '.join(a[1:])}"
        return "🔧 Aise likho: pc arduino COM3 LED ON"
    except ImportError:
        return "❌ pyserial nahi — install: pip install pyserial (phir pc arduino list)"

def in_robot(a):
    return ("🤖 ROBOT ARM: serial/USB protocol ke saath control ho sakta hai.\n"
            "• pc arduino se simple arms chalte hain\n• Advanced (ROS) ke liye: pc raspberry bridge\n"
            "Safety pehle — pehle chhote moves test karo.")

def in_cctv(a):
    url = a[0] if a else ""
    if not url:
        return "📹 Aise likho: pc cctv rtsp://192.168.1.10/stream (ya http url)"
    _pc(f"open {url}")
    return "📹 CCTV feed khol raha hoon..."

def in_sensor(a):
    return ("🌡️ SENSORS:\n" + _tlist("templog", 5) + "\n" +
            "IoT sensor alerts: pc iot motion | pc iot doorbell | pc water leak | pc gas leak | pc fire alert")

# ============================================================
# W. WOW FEATURES (15)
# ============================================================
def w_timemachine(a):
    q = (a[0] if a else "").strip()
    h = EDIR / "history.jsonl"
    if not h.exists():
        return "⏳ Abhi koi history nahi."
    rows = h.read_text(encoding="utf-8").strip().splitlines()
    if q:
        rows = [r for r in rows if q in r]
    if not rows:
        return f"⏳ '{q}' ke liye kuch nahi mila."
    return f"⏳ TIME MACHINE ({q or 'sab'}):\n" + "\n".join(rows[-15:])

def w_replay(a):
    h = EDIR / "history.jsonl"
    if not h.exists():
        return "⏪ Abhi koi history nahi."
    rows = h.read_text(encoding="utf-8").strip().splitlines()[-15:]
    return "⏪ PC TIME TRAVEL (last 15 kaam):\n" + "\n".join(r[:150] for r in reversed(rows))

def w_undo(a):
    tab = a[0] if a else ""
    if tab not in DOMAIN_TABLES:
        return ("↩️ Aise likho: pc undo <table> — tables: " + ", ".join(sorted(DOMAIN_TABLES)) +
                "\n(Har table ki aakhri entry delete hogi)")
    name = DOMAIN_TABLES[tab][0]
    con = _db2()
    cur = con.execute("DELETE FROM %s WHERE id=(SELECT MAX(id) FROM %s)" % (name, name))
    con.commit()
    con.close()
    return f"↩️ {tab}: aakhri entry undo ({cur.rowcount} row)."

def w_ghost(a):
    if a and a[0] in ("off", "band"):
        _mode_off("ghost")
        return "👻 Ghost mode OFF."
    _mode_on("ghost")
    return "👻 GHOST MODE ON — background kaam chupke se honge, notifications kam."

def w_stealth(a):
    if a and a[0] in ("off", "band"):
        _mode_off("stealth")
        return "🥷 Stealth OFF."
    _mode_off("ghost")
    _mode_on("stealth")
    return "🥷 STEALTH MODE ON — bilkul silent (koi sound/popup nahi)."

def w_focusshield(a):
    _mode_on("focus")
    _pc("distraction block")
    return "🛡️ FOCUS SHIELD: focus mode + distraction block ON. off: pc focus off"

def w_panic(a):
    try:
        _LIVE["stop"] = True
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    _USB["on"] = False
    _pc("rec screen stop")
    _mode_on("safe")
    _pc("volume mute")
    notify("OKTIMAS PANIC", "Sab loops rok diye — SAFE MODE ON")
    return "🚨 PANIC: live captions stop, USB watcher stop, recording stop, mute, SAFE MODE ON.\nNormal wapis: pc safe mode off"

def _mode_toggle(label, key, extra=""):
    def h(a):
        if a and a[0] in ("off", "band"):
            _mode_off(key)
            return f"{label} OFF."
        _mode_on(key)
        return f"{label} ON. {extra}"
    return h

def w_travelmode(a):
    if a and a[0] in ("off", "band"):
        _mode_off("travel")
        _ps("powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c")
        return "✈️ Travel mode OFF — performance plan wapis."
    _mode_on("travel")
    _ps("powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e")
    return "✈️ TRAVEL MODE: battery plan ON. (pc battery saver bhi chala sakte ho)"

def w_presentation(a):
    if a and a[0] in ("off", "band"):
        _mode_off("presentation")
        return "🖥️ Presentation mode OFF."
    _mode_on("presentation")
    _pc("volume mute")
    return "🖥️ PRESENTATION MODE: mute + notifications silent. Screen clean rakho!"

def w_meetingmode(a):
    if a and a[0] in ("off", "band"):
        _mode_off("meeting")
        return "🎥 Meeting mode OFF."
    _mode_on("meeting")
    return ("🎥 MEETING MODE ON:\n" + in_mic([]) +
            "\nCamera/mic permission check karo — notifications silent hain.")

def w_deepwork(a):
    if a and a[0] in ("off", "band"):
        _mode_off("deepwork")
        _mode_off("focus")
        return "🧠 Deep work OFF — wapis aa gaye."
    _mode_on("deepwork")
    return w_focusshield([]).replace("🛡️ FOCUS SHIELD", "🧠 DEEP WORK") + "\nTimer: pc focus 50"

# ============================================================
# CATALOG — 16 sections, 285 powers (spec names verbatim)
# ============================================================
EMPIRE2_CATS = {
    "A1. ♿ Accessibility Empire (20)":
        "screen reader|doc read|voice nav|eye mode|large text|high contrast|one hand|switch access|"
        "head control|voice mouse|auto type|stt|tts|subtitles|live captions|sign support|"
        "color blind|dyslexia|focus assist|voice alert",
    "A2. 🎓 Education Empire (20)":
        "study plan|homework|notes|pdfsum|flashcards|quiz|exam remind|assignments|class join|lec rec|"
        "lec trans|papers|citation|plagiarism|grammar|slides|report format|lang learn|typing|study streak",
    "A3. 🎨 Creative Empire (20)":
        "image ai|logo|thumbnail|poster|banner|card|resume|invoice design|deck|video edit|"
        "reel|podcast|voiceover|sub style|photo enhance|photo restore|face enhance|object remove|bg change|brand kit",
    "A4. 🎮 Gaming Empire (15)":
        "game run|game optimize|fps|game rec|highlight|stream start|stream alerts|chat mod|"
        "clip upload|game backup|mod|controller|macro|anti lag|game time",
    "A5. 🏠 Smart Home & IoT Empire (20)":
        "iot lights|iot fan|iot ac|iot tv|iot lock|iot camera|iot motion|iot doorbell|iot plug|"
        "energy|solar|ups|temp|iot water|iot gas|iot fire|voice home|iot routine|away mode|guest mode",
    "A6. 🩺 Health & Personal Life Empire (20)":
        "water|med|workout|sleep log|steps|calorie|mood log|habit|prayer|quran|birthday|anniv|bill|"
        "sub|budget|split|shop|recipe|meal|travel",
    "A7. 💼 Freelancer Empire (20)":
        "proposal|portfolio|client|invoice auto|pay remind|contract|time track|proj|deadline|client report|"
        "upwork|fiverr|linkedin|follow up|feedback|rate calc|tax|invoice pdf|onboard|recurring",
    "A8. 🛒 E-commerce Empire (20)":
        "product|price watch|stock alert|order process|invoice|ship label|reply|review add|review analyze|"
        "competitor|discount|cart|desc|listing seo|sync|biz dashboard|profit|return|supplier|bulk upload",
    "A9. 🏢 Industry-Specific Empire (20)":
        "re|plead|tenant|hosp|patient|pharma|school|hotel|resto|gym|salon|fleet|warehouse|construction|"
        "legal|court date|claim|bank parse|sales|salary",
    "A10. 🧪 Research & Data Empire (15)":
        "research|sources|factcheck|data clean|data merge|anonymize|survey|sentiment|trends|"
        "keyword research|comp research|market report|price history|news monitor|research report",
    "A11. 🧠 Local AI & Privacy Empire (15)":
        "local ai|local llm|private|nocloud|local voice|local ocr|local img|encrypt|airgap|privacy|"
        "data delete|consent|model switch|gpu|battery saver",
    "A12. 🧑‍💻 Power User Empire (20)":
        "cmd create|tool build|plugin|extension|theme|my dashboard|trigger add|persona|voices|shortcut|"
        "script save|snippet|api test|webhook|debug|debug step|simulate|dryrun|profile|export all",
    "A13. 🌐 Communication Empire (15)":
        "inbox|smart reply|translate msg|tone|msg schedule|bulk msg|phonebook|call log|meeting notes|"
        "actions|followup|spam|alert|voice trans|voice reply",
    "A14. 📅 Life Operating System (15)":
        "morning|work routine|evening|night|review weekly|review monthly|life goal|streak|focus session|"
        "break|eye rest|posture|detox|screen time|life dashboard",
    "A15. 🏭 Industrial & Hardware Empire (15)":
        "print job|scan doc|usb task|ext backup|cam import|mic control|speaker|bluetooth|dual monitor|kvm|"
        "raspberry|arduino|robot|cctv|sensor",
    "W. 🧭 15 Extra Wow Features":
        "time machine|time travel|undo|ghost|stealth|focus shield|panic|safe mode|kid mode|guest mode|"
        "travel mode|presentation|meeting mode|exam mode|deep work",
}

E2_HELP = (
    "👑 PC EMPIRE 2 — 285 Remaining Advanced Powers (16 sections):\n"
    "  A1 ♿ Accessibility (20) | A2 🎓 Education (20) | A3 🎨 Creative (20) | A4 🎮 Gaming (15)\n"
    "  A5 🏠 Smart Home/IoT (20) | A6 🩺 Health (20) | A7 💼 Freelancer (20) | A8 🛒 E-commerce (20)\n"
    "  A9 🏢 Industry (20) | A10 🧪 Research (15) | A11 🧠 Local AI/Privacy (15) | A12 🧑‍💻 Power User (20)\n"
    "  A13 🌐 Communication (15) | A14 📅 Life OS (15) | A15 🏭 Industrial (15) | W 🧭 Wow (15)\n"
    "  p2 help — ye list | pc <koi bhi power> — seedha chalao\n"
    "TOTAL: 455 core + 205 empire + 285 empire2 + 190 empire3 + 135 empire4 + 140 empire5 = **1,530+ capabilities**")

# ============================================================
# REGISTRATIONS (285 keys)
# ============================================================
def _reg_all():
    # help
    R2("p2", lambda a: E2_HELP)
    R2("p2 help", lambda a: E2_HELP)
    R2("empire2 help", lambda a: E2_HELP)
    # A1 Accessibility
    R2("screen reader", a_screen_reader)
    R2("doc read", a_doc_read)
    R2("voice nav", a_voice_nav)
    R2("eye mode", a_eye_mode)
    R2("large text", a_large_text)
    R2("high contrast", lambda a: _a11y_flag("High Contrast", "high_contrast"))
    R2("one hand", lambda a: _a11y_flag("One-Hand Mode", "one_hand"))
    R2("switch access", lambda a: _a11y_flag("Switch Access", "switch"))
    R2("head control", lambda a: _a11y_flag("Head Movement Control", "head"))
    R2("voice mouse", a_voice_mouse)
    R2("auto type", a_auto_type)
    R2("stt", a_stt)
    R2("tts", a_tts)
    R2("subtitles", a_subtitles)
    R2("live captions", a_live_caption)
    R2("sign support", a_sign_support)
    R2("color blind", lambda a: _a11y_flag("Color Blind Mode", "color_blind"))
    R2("dyslexia", lambda a: _a11y_flag("Dyslexia Mode", "dyslexia"))
    R2("focus assist", a_focus_assist)
    R2("voice alert", a_voice_alert)
    # A2 Education
    R2("study plan", e2_studyplan)
    R2("homework", e2_homework)
    R2("notes", e2_notes)
    R2("pdfsum", e2_pdfsum)
    R2("flashcards", e2_flash)
    R2("quiz", lambda a: e2_flash(["quiz"] + list(a)))
    R2("exam remind", e2_examremind)
    R2("assignments", e2_homework)
    R2("class join", e2_classjoin)
    R2("lec rec", e2_lecrec)
    R2("lec trans", e2_lectrans)
    R2("papers", e2_paperfind)
    R2("citation", e2_citation)
    R2("plagiarism", e2_plagiarism)
    R2("grammar", e2_grammar)
    R2("slides", e2_slides)
    R2("report format", e2_reportfmt)
    R2("lang learn", e2_langlearn)
    R2("typing", e2_typing)
    R2("study streak", lambda a: e2_streak(a))
    # A3 Creative
    R2("image ai", c_imgai)
    R2("logo", c_design("logo", "AI Logo"))
    R2("thumbnail", c_design("thumbnail", "YouTube Thumbnail"))
    R2("poster", c_design("poster", "Poster"))
    R2("banner", c_design("banner", "Banner"))
    R2("card", c_design("card", "Business Card"))
    R2("resume", c_resume)
    R2("invoice design", c_invoicedesign)
    R2("deck", lambda a: e2_slides(a))
    R2("video edit", c_videoedit)
    R2("reel", c_reel)
    R2("podcast", c_podcast)
    R2("voiceover", c_voiceover)
    R2("sub style", c_substyle)
    R2("photo enhance", _pil_photo("enhance", "Photo Enhancer"))
    R2("photo restore", _pil_photo("restore", "Old Photo Restore"))
    R2("face enhance", _pil_photo("face", "Face Enhancer"))
    R2("object remove", c_object_remove)
    R2("bg change", c_bg_change)
    R2("brand kit", c_brandkit)
    # A4 Gaming
    R2("game add", g_add)
    R2("game run", g_run)
    R2("game optimize", g_optimize)
    R2("fps", g_fps)
    R2("game rec", g_rec)
    R2("highlight", g_highlight)
    R2("stream start", g_stream_start)
    R2("stream alerts", g_stream_alerts)
    R2("chat mod", g_chat_mod)
    R2("clip upload", g_clip_upload)
    R2("game backup", g_backup)
    R2("mod", g_mods)
    R2("controller", g_controller)
    R2("macro", g_macro)
    R2("anti lag", g_antlag)
    R2("game time", g_time)
    # A5 IoT
    R2("iot add", iot_add)
    R2("iot lights", iot_lights)
    R2("iot fan", iot_fan)
    R2("iot ac", iot_ac)
    R2("iot tv", iot_tv)
    R2("iot lock", iot_lock, danger=True)
    R2("iot camera", iot_camera)
    R2("iot motion", lambda a: iot_motion())
    R2("iot doorbell", lambda a: iot_doorbell())
    R2("iot plug", iot_plug)
    R2("energy", iot_energy)
    R2("solar", iot_solar)
    R2("ups", iot_ups)
    R2("temp", iot_temp)
    R2("iot water", lambda a: iot_water())
    R2("iot gas", lambda a: iot_gas())
    R2("iot fire", lambda a: iot_fire())
    R2("voice home", iot_voice_home)
    R2("iot routine", iot_routine)
    R2("away mode", iot_away)
    R2("guest mode", iot_guest)
    # A6 Health
    R2("water", h_water)
    R2("med", h_med)
    R2("workout", h_workout)
    R2("sleep log", h_sleep)
    R2("steps", h_steps)
    R2("calorie", h_calorie)
    R2("mood log", h_mood)
    R2("habit", h_habit)
    R2("prayer", h_prayer)
    R2("quran", h_quran)
    R2("birthday", h_birthday)
    R2("anniv", h_anniv)
    R2("bill", h_bill)
    R2("sub", h_sub)
    R2("budget", h_budget)
    R2("split", h_split)
    R2("shop", h_shop)
    R2("recipe", h_recipe)
    R2("meal", h_meal)
    R2("travel", h_travel)
    # A7 Freelancer
    R2("proposal", f_proposal)
    R2("portfolio", f_portfolio)
    R2("client", f_client)
    R2("invoice auto", f_invauto)
    R2("pay remind", f_payremind)
    R2("contract", f_contract)
    R2("time track", f_timetrack)
    R2("proj", f_proj)
    R2("deadline", f_deadline)
    R2("client report", f_report)
    R2("upwork", f_upwork)
    R2("fiverr", f_fiverr)
    R2("linkedin", f_linkedin)
    R2("follow up", f_followup)
    R2("feedback", f_feedback)
    R2("rate calc", f_rate)
    R2("tax", f_tax)
    R2("invoice pdf", f_invoicepdf)
    R2("onboard", f_onboard)
    R2("recurring", f_recurring)
    # A8 E-commerce
    R2("product", ec2_product)
    R2("price watch", ec2_pricewatch)
    R2("stock alert", ec2_stockalert)
    R2("order process", ec2_orderproc)
    R2("ship label", ec2_label)
    R2("reply", ec2_reply)
    R2("review add", ec2_reviewadd)
    R2("review analyze", lambda a: ec2_reviewan(a))
    R2("competitor", ec2_competitor)
    R2("discount", ec2_discount)
    R2("cart", ec2_cart)
    R2("desc", ec2_desc)
    R2("listing seo", ec2_seo)
    R2("sync", ec2_sync)
    R2("profit", ec2_profit)
    R2("return", ec2_return)
    R2("supplier", ec2_supplier)
    R2("bulk upload", ec2_bulk)
    # A9 Industry
    R2("re", _dom("re", "Real Estate"))
    R2("plead", _dom("plead", "Property Leads"))
    R2("tenant", _dom("tenant", "Tenants"))
    R2("hosp", _dom("hosp", "Hospital Appointments"))
    R2("patient", _dom("patient", "Patient Records"))
    R2("pharma", _dom("pharma", "Pharmacy Stock"))
    R2("school", _dom("school", "School Management"))
    R2("hotel", _dom("hotel", "Hotel Bookings"))
    R2("resto", _dom("resto", "Restaurant Orders"))
    R2("gym", _dom("gym", "Gym Members"))
    R2("salon", _dom("salon", "Salon Appointments"))
    R2("fleet", _dom("fleet", "Transport Fleet"))
    R2("warehouse", _dom("warehouse", "Warehouse"))
    R2("construction", _dom("construction", "Construction Projects"))
    R2("legal", _dom("legal", "Legal Cases"))
    R2("court date", r_court)
    R2("claim", _dom("claim", "Insurance Claims"))
    # A10 Research
    R2("research", r2_deep)
    R2("sources", r2_sources)
    R2("factcheck", r2_factcheck)
    R2("data clean", r2_clean)
    R2("data merge", r2_merge)
    R2("anonymize", r2_anon)
    R2("survey", r2_survey)
    R2("sentiment", r2_sentiment)
    R2("trends", r2_trends)
    R2("keyword research", r2_kw)
    R2("comp research", r2_comp)
    R2("market report", r2_market)
    R2("price history", r2_pricehist)
    R2("news monitor", r2_newsmon)
    R2("research report", r2_report)
    # A11 Local AI / Privacy
    R2("local ai", p_local)
    R2("local llm", p_localllm)
    R2("private", p_private)
    R2("nocloud", p_nocloud)
    R2("local voice", p_localvoice)
    R2("local ocr", p_localocr)
    R2("local img", p_localimg)
    R2("encrypt", p_encrypt)
    R2("decrypt", p_decrypt)
    R2("airgap", p_airgap)
    R2("privacy", p_privdash)
    R2("data delete", p_datadel, danger=True)
    R2("consent", p_consent)
    R2("model switch", p_modelswitch)
    R2("gpu", p_gpuopt)
    R2("battery saver", p_batsaver)
    # A12 Power User
    R2("cmd create", u_cmdcreate, danger=True)
    R2("cmd list", u_cmdlist)
    R2("tool build", u_toolbuild, danger=True)
    R2("tool run", u_toolrun, danger=True)
    R2("plugin", u_plugin, danger=True)
    R2("extension", u_extension)
    R2("theme", u_theme)
    R2("my dashboard", u_mydashboard)
    R2("trigger add", u_trigger)
    R2("persona", u_persona)
    R2("voices", u_voiceset)
    R2("shortcut", u_shortcut)
    R2("script save", u_scriptsave, danger=True)
    R2("script run", u_scriptrun, danger=True)
    R2("snippet", u_snippet)
    R2("api test", u_apitest)
    R2("webhook", u_webhook)
    R2("debug", u_debug)
    R2("debug step", u_debug)
    R2("simulate", u_simulate)
    R2("dryrun", u_dryrun)
    R2("profile", u_profile)
    R2("export all", u_export)
    R2("import all", u_import, danger=True)
    # A13 Communication
    R2("inbox", cm_inbox)
    R2("smart reply", cm_smartreply)
    R2("translate msg", cm_translate)
    R2("tone", cm_tone)
    R2("msg schedule", cm_schedule)
    R2("bulk msg", cm_bulk)
    R2("phonebook", cm_contacts)
    R2("call log", cm_calllog)
    R2("meeting notes", cm_meetnotes)
    R2("actions", cm_actions)
    R2("followup", cm_followup)
    R2("spam", cm_spam)
    R2("alert", cm_alert)
    R2("voice trans", cm_vtrans)
    R2("voice reply", cm_vreply)
    # A14 Life OS
    R2("morning", lambda a: lo_routine(["morning"]))
    R2("work routine", lambda a: lo_routine(["work"]))
    R2("evening", lambda a: lo_routine(["evening"]))
    R2("night", lambda a: lo_routine(["night"]))
    R2("review weekly", lambda a: lo_review(["weekly"]))
    R2("review monthly", lambda a: lo_review(["monthly"]))
    R2("routine", lo_routine)
    R2("review", lo_review)
    R2("life goal", lo_goal)
    R2("streak", lo_streak)
    R2("focus session", lo_focus)
    R2("break", lo_break)
    R2("eye rest", lo_eye)
    R2("posture", lo_posture)
    R2("detox", lo_detox)
    R2("screen time", lo_screentime)
    R2("life dashboard", lo_dashboard)
    # A15 Industrial
    R2("print job", in_print)
    R2("scan doc", in_scan)
    R2("usb task", in_usb)
    R2("ext backup", in_backup)
    R2("cam import", in_camera)
    R2("mic control", in_mic)
    R2("speaker", in_speaker)
    R2("bluetooth", in_bt)
    R2("dual monitor", in_dualmon)
    R2("kvm", in_kvm)
    R2("raspberry", in_pi, danger=True)
    R2("arduino", in_arduino)
    R2("robot", in_robot)
    R2("cctv", in_cctv)
    R2("sensor", in_sensor)
    # W Wow
    R2("time machine", w_timemachine)
    R2("time travel", w_replay)
    R2("undo", w_undo, danger=True)
    R2("ghost", w_ghost)
    R2("stealth", w_stealth)
    R2("focus shield", w_focusshield)
    R2("panic", w_panic)
    R2("safe mode", _mode_toggle("🛡 SAFE MODE", "safe", "Danger tools block."))
    R2("kid mode", _mode_toggle("🧒 KID MODE", "kid", "Bachon ke liye limited PC."))
    R2("travel mode", w_travelmode)
    R2("presentation", w_presentation)
    R2("meeting mode", w_meetingmode)
    R2("exam mode", _mode_toggle("📝 EXAM MODE", "exam", "Sirf allowed tools."))
    R2("deep work", w_deepwork)
    # saved custom commands (restart-proof)
    for _al, _ph in _jload(ALIASES_F, {}).items():
        EMPIRE2_COMMANDS[_al] = (lambda aa, _p=_ph: _pc(_p))


def register_into(PA):
    _reg_all()
    PA.CATS.update({"EMPIRE2 " + k: v for k, v in EMPIRE2_CATS.items()})
    PA.COMMANDS.update(EMPIRE2_COMMANDS)
    PA.DANGER.update({k: "empire2-danger" for k in _EMPIRE2_DANGER})
    return len(EMPIRE2_COMMANDS)


if __name__ == "__main__":
    print("EMPIRE2_CATS sections:", len(EMPIRE2_CATS))
    print("catalog tools:", sum(len(v.split("|")) for v in EMPIRE2_CATS.values()))
    n = register_into(__import__("brain.pc_automation", fromlist=["x"]))
    print("registered commands:", n, "| danger:", len(_EMPIRE2_DANGER))
