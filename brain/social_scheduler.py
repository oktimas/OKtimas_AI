"""
OKTIMAS SOCIAL SCHEDULER v1.0 — draft-and-HOLD post queue (Twitter/X,
Instagram, LinkedIn)
==========================================================================
Blueprint Batch E. SAFETY MODEL (WhatsApp jaisa):
- `social draft` = sirf LOCAL save — net par KUCH NAHI jata
- `social queue/due/rm` = read-only manage
- `social send <id>` = explicit approval gate: browser composer KHOOLTA
  hai + text best-effort fill karta hai — LEKIN Submit/Post button kabhi
  nahi dabata. FINAL CLICK Hassan khud karta hai, phir `social done <id>`
- per-platform daily cap (x:5, insta:3, linkedin:3) + audit log
KISS principle: koi autopost, koi secrets, koi surprise.
Router: social status|draft <plat> | <text>|queue|due|rm <id>|send <id>|done <id>
"""
import os
import re
import json
import time
import hashlib
from datetime import datetime, timedelta

# --- silent-failure logging (project pattern) ---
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


QUEUE_FILE = os.path.join("brain", "social_queue.json")
LOG_FILE = os.path.join("brain", "social_log.json")
TIME_FMT = "%Y-%m-%d %H:%M"          # local time string drafts mein

PLATFORMS = {
    "x": {"aliases": ("x", "twitter"), "len": 280, "day": 5,
          "url": "https://x.com/compose/post"},
    "insta": {"aliases": ("insta", "instagram"), "len": 2200, "day": 3,
              "url": "https://www.instagram.com/"},
    "linkedin": {"aliases": ("linkedin",), "len": 3000, "day": 3,
                 "url": "https://www.linkedin.com/feed/"},
}
MAX_QUEUE = 60
LOG_KEEP = 200


def _load_j(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            v = json.load(f)
        return v if v is not None else default
    except FileNotFoundError:
        return default
    except Exception as e:
        _sf_log(__file__, 0, e)
        return default


def _save_j(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    except Exception as e:
        _sf_log(__file__, 0, e)


# ---------------- pure helpers (offline-testable) ----------------
def norm_platform(p):
    """'X'|'Twitter'|'insta'... -> canonical key ya None."""
    s = str(p or "").strip().lower()
    for key, meta in PLATFORMS.items():
        if s in meta["aliases"]:
            return key
    return None


def _clean_text(text, plat):
    cap = PLATFORMS.get(plat, {}).get("len", 2000)
    # control-chars mukt, double-space nipta, hard cap
    t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", str(text or ""))
    t = re.sub(r"[ \t]+", " ", t).strip()
    lines = [ln.strip() for ln in t.splitlines()]
    t = "\n".join(ln for ln in lines if ln)
    return t[:cap]


def _new_id():
    return "S" + hashlib.sha1(str(time.time()).encode()).hexdigest()[:6]


def parse_when(s, now_ts=None):
    """'YYYY-MM-DD HH:MM' | '+15m' | '+2 h' -> local dt ya None (ab)."""
    s = str(s or "").strip().lower()
    if not s:
        return None
    m = re.fullmatch(r"\+?(\d+)([mhd])", s)
    if m:
        n, u = int(m.group(1)), m.group(2)
        secs = {"m": 60, "h": 3600, "d": 86400}[u] * n
        return datetime.now() + timedelta(seconds=min(secs, 7 * 86400))
    try:
        return datetime.strptime(s, TIME_FMT)
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%H:%M"):
        try:
            dt = datetime.strptime(s, fmt)
            if fmt == "%H:%M":
                dt = dt.replace(year=datetime.now().year,
                                month=datetime.now().month,
                                day=datetime.now().day)
                if now_ts and dt.timestamp() < now_ts - 60:
                    dt += timedelta(days=1)
            return dt
        except ValueError:
            continue
    return None


def add_entry(entries, platform, text, when="", _now=None):
    """Pure-ish add: (updated, entry|'ERR: msg'). Length + platform check."""
    plat = norm_platform(platform)
    if plat is None:
        return entries, None, ("ERR: platform sirf: " + ", ".join(PLATFORMS))
    clean = _clean_text(text, plat)
    if not clean or len(clean) < 3:
        return entries, None, "ERR: text bohat chhota/khali"
    placed = parse_when(when)
    entry = {
        "id": _new_id(),
        "platform": plat,
        "text": clean,
        "when": placed.strftime(TIME_FMT) if placed else "",
        "when_ts": round(placed.timestamp()) if placed else 0,
        "status": "hold",                     # hold | composer | posted | skip
        "created": datetime.now().strftime(TIME_FMT),
    }
    if len(entries) >= MAX_QUEUE and any(e.get("status") == "hold"
                                        for e in entries):
        return entries, None, f"ERR: queue full ({MAX_QUEUE}) — kuch rm karo"
    entries.append(entry)
    return entries, entry, ""


def due_entries(entries, now_ts=None):
    """Hold entries jinka waqt aa gaya — SIRF DISPLAY (post NAHI hota)."""
    now_ts = now_ts or time.time()
    return [e for e in (entries or [])
            if e.get("status") == "hold"
            and int(e.get("when_ts") or 0) <= now_ts and e.get("when_ts")]


def today_sent(log, platform, day=None):
    day = day or datetime.now().strftime("%Y-%m-%d")
    return sum(1 for e in (log or [])
               if str(e.get("platform")) == platform
               and str(e.get("ts", "")).startswith(day)
               and str(e.get("action")) == "done")


def cap_fine(platform, log):
    meta = PLATFORMS[platform]
    n = today_sent(log, platform)
    return n >= meta["day"], n, meta["day"]


def _find(entries, sid):
    return next((e for e in (entries or [])
                 if str(e.get("id")) == str(sid)), None)


# ---------------- browser compose (best-effort, NO submit) ----------------
_X_FILL = """(txt) => {
  const ed = document.querySelector("[data-testid='tweetTextarea_0']")
             || document.querySelector("[contenteditable='true'][role='textbox']");
  if (!ed) return false;
  ed.focus();
  document.execCommand('insertText', false, txt);
  return (ed.innerText || '').length > 3;
}"""


def _compose_best_effort(platform, text):
    """Browser composer kholo + text (best-effort) dalo. Submit NAHI."""
    from brain.browser_layer import browser_engine as en
    url = PLATFORMS[platform]["url"]
    r = en.goto(url)
    if r and "❌" in str(r):
        return None, f"goto fail: {str(r)[:70]}"
    en._guard()
    try:
        page = en._page
        if page and platform == "x":
            ok = page.evaluate(_X_FILL, text[:PLATFORMS["x"]["len"]])
            return (True if ok else False), ""
        return False, ""
    except Exception as e:
        _sf_log(__file__, 0, e)
        return False, str(e)[:70]


# ---------------- router ----------------
def command(text=""):
    t = str(text or "").strip()
    low = t.lower()
    parts = t.split()
    entries = _load_j(QUEUE_FILE, [])
    if not low or low.startswith(("help", "status", "social help")):
        plat_stats = ", ".join(
            f"{k}: {today_sent(_load_j(LOG_FILE, []), k)}/{PLATFORMS[k]['day']}"
            for k in PLATFORMS)
        holds = sum(1 for e in entries if e.get("status") == "hold")
        return (f"📆 SOCIAL SCHEDULER — queue {len(entries)}/{MAX_QUEUE} "
                f"(hold {holds}) | aaj sent {plat_stats}\n"
                "   social draft x | <text>        — DRAFT (kuch nahi jata)\n"
                "   social draft insta | <text> | +2h  — jab time dena ho\n"
                "   social queue | due | rm <id>\n"
                "   social send <id>   — composer KHOOLTA hai, click NAHI\n"
                "   social done <id>   — tumne click kar diya; audit log")
    if low.startswith("draft "):
        body = t[len("draft "):]
        if "|" not in body:
            return ("❌ Format: social draft <x|insta|linkedin> | <text> "
                    "[| <when: +2h ya 2026-11-01 09:30>]")
        left, rest = body.split("|", 1)
        plat_key = norm_platform(left)
        if plat_key is None:
            return (f"❌ Platform '{left.strip()}' nahi — sirf: "
                    + ", ".join(PLATFORMS))
        bits = [b for b in rest.split("|") if b]
        msg, when = bits[0], (bits[1].strip() if len(bits) > 1 else "")
        entries, entry, err = add_entry(entries, plat_key, msg, when)
        if err:
            return err
        _save_j(QUEUE_FILE, entries)
        wtxt = entry["when"] or "(waqt: jab tum 'send' kahoge)"
        return (f"📝 DRAFT HOLD ({entry['id']}) — net par KUCH NAHI gaya:\n"
                f"   {plat_key.upper()} @ {wtxt} → {entry['text'][:80]}"
                f"{'…' if len(entry['text']) > 80 else ''}\n"
                f"   Bhejne ke liye: 'social send {entry['id']}' — phir "
                f"final click TUM khud, aur 'social done "
                f"{entry['id']}' confirm")
    if low.startswith(("queue", "list", "social queue")):
        if not entries:
            return ("📭 Queue khali — 'social draft x | <text>' se banao "
                    "(DRAFT kuch nahi bhejta)")
        lines = [f"📆 SOCIAL QUEUE — {len(entries)}"]
        for e in entries[-25:]:
            lines.append(f"  • {e['id']} [{e['status'].upper()}] "
                         f"{e['platform']} @{e['when'] or '—'} — "
                         f"{e['text'][:48]!r}")
        return "\n".join(lines)
    if low == "due":
        due = due_entries(entries)
        if not due:
            return "⏳ Koi entry due nahi (ya queue khali)"
        lines = [f"⏰ DUE (ab post NAHI hongi — send tumse): {len(due)}"]
        for e in due:
            lines.append(f"  • {e['id']} {e['platform']} — {e['text'][:50]!r}")
        lines.append("→ 'social send <id>' = approval gate; final click TUM")
        return "\n".join(lines)
    if low.startswith("rm "):
        sid = parts[-1]
        keep = [e for e in entries if str(e.get("id")) != str(sid)]
        if len(keep) == len(entries):
            return f"❌ {sid} nahi mila — 'social queue'"
        _save_j(QUEUE_FILE, keep)
        return f"🗑️ {sid} removed (hold record bhi gaya)"
    if low.startswith("send "):
        sid = parts[-1]
        e = _find(entries, sid)
        if not e:
            return f"❌ {sid} nahi mila — 'social queue'"
        if e.get("status") not in ("hold",):
            return (f"ℹ️ {sid} status '{e['status']}' hai — dobara send "
                    f"sirf hold par")
        log = _load_j(LOG_FILE, [])
        blocked, n, cap = cap_fine(e["platform"], log)
        if blocked:
            return (f"🛑 {e['platform']} DAILY CAP ({n}/{cap}) — aaj bas; "
                    f"safety (kal doarra try karo)")
        if e.get("when_ts") and time.time() < e["when_ts"]:
            return (f"⏳ Time abhi aaya nahi @{e['when']} — 'due' later; "
                    f"force karna ho to pehle 'social rm' phir naya draft "
                    f"banao bina time")
        ok, note = _compose_best_effort(e["platform"], e["text"])
        e["status"] = "composer"
        _save_j(QUEUE_FILE, entries)
        log.append({"ts": datetime.now().strftime(TIME_FMT),
                    "action": "compose", "id": sid,
                    "platform": e["platform"]})
        _save_j(LOG_FILE, log[-LOG_KEEP:])
        text_preview = e["text"][:60]
        lines = ([f"🪟 COMPOSER KHOOLA ({e['platform']}) — text filled: "
                  f"{'haan' if ok else 'nahi'}"
                  + (f" ({note})" if note and not ok else "")]
                 if ok is not None else ["🪟 Composer attempt fail"])
        lines.append(f"   Draft: {text_preview!r}…")
        lines.append("   ⚠️ CLICK/POST button MEIN NAHI daba raha. TUM "
                     "browser mein final click karo, phir "
                     f"'social done {sid}' likhna — audit pakka.")
        return "\n".join(lines)
    if low.startswith("done "):
        sid = parts[-1]
        e = _find(entries, sid)
        if not e:
            return f"❌ {sid} nahi mila"
        if e.get("status") != "composer":
            return f"ℹ️ {sid} composer par nahi tha ({e.get('status')})"
        e["status"] = "posted"
        _save_j(QUEUE_FILE, entries)
        log = _load_j(LOG_FILE, [])
        log.append({"ts": datetime.now().strftime(TIME_FMT),
                    "action": "done", "id": sid,
                    "platform": e["platform"]})
        _save_j(LOG_FILE, log[-LOG_KEEP:])
        n = today_sent(log, e["platform"])
        cap = PLATFORMS[e["platform"]]["day"]
        return (f"✅ POSTED ({sid}/{e['platform']}) — audit recorded. "
                f"Aaj {n}/{cap}.")
    return command("")


if __name__ == "__main__":
    print(command("status"))
