# -*- coding: utf-8 -*-
"""NL AGENT (Wave-22) — 'bas message bhejo, kaam ho jaye'

Plain Roman Urdu/English message → PC AUTOMATION ke 660 tools.
Zero-LLM routing: phrase-table + fuzzy. Chaining: "aur / phir / then / and".
Danger tools (shutdown/delete...) pc router ke confirm-gate se hi guzarte hain.
Return: combined output string, ya None (koi confidence nahi → LLM path).
"""

import re
from datetime import datetime
from difflib import SequenceMatcher

_PC = None
_WP = None


def _pc_run(cmd):
    global _PC
    if _PC is None:
        from brain.pc_automation import pc_automation_command as _PC  # noqa
    return str(_PC("pc " + cmd))


def _wp_run(cmd):
    global _WP
    if _WP is None:
        from brain.web_power import web_power_command as _WP  # noqa
    return str(_WP(cmd))


# ---------------------------------------------------------------- patterns
# (compiled_regex, example_text, builder(m, low) -> ("pc"|"wp", cmd) | None)
PATTERNS = [
    # ---- status / health (sab se common insan-i sawalat) ----
    (re.compile(r"battery|battry|batery"), "battery kitni hai",
     lambda m, l: ("pc", "battery")),
    (re.compile(r"\bcpu\b|processor"), "cpu check karo", lambda m, l: ("pc", "cpu")),
    (re.compile(r"\bram\b|memory kitni|memory check"), "ram kitni hai",
     lambda m, l: ("pc", "ram")),
    (re.compile(r"\bdisk\b|storage|space kitni|space kitna"), "disk space",
     lambda m, l: ("pc", "disk")),
    (re.compile(r"health|sehat|system kaisa|pc kaisa|laptop kaisa|computer kaisa"),
     "system kaisa hai", lambda m, l: ("pc", "health")),
    (re.compile(r"internet (?:hai|chal|check|status)|net (?:hai|chal|check)|wifi (?:hai|check|status)|online hai"),
     "internet chal raha hai?", lambda m, l: ("pc", "report internet")),
    (re.compile(r"wifi (?:on|chalu|on karo|chala)"), "wifi on karo",
     lambda m, l: ("pc", "wifi on")),
    (re.compile(r"wifi (?:off|band)"), "wifi band karo",
     lambda m, l: ("pc", "wifi off")),
    (re.compile(r"time kya|kitne baje|waqt kya|time bata|date kya|tareekh|aaj kis din"),
     "time kya hua",
     lambda m, l: ("say", "🕐 " + datetime.now().strftime("%Y-%m-%d %H:%M:%S (%A)"))),
    (re.compile(r"(?:daily|rozana|aaj ka|aaj ki) report|report (?:do|dikhao|batao|sunao|sunade)"),
     "meri daily report do", lambda m, l: ("pc", "report daily")),

    # ---- screenshots / vision ----
    (re.compile(r"screenshot|screen ?shot|screen ki (?:photo|pic|tasveer)"),
     "screenshot lo", lambda m, l: ("pc", "shot full")),
    (re.compile(r"screen (?:padh|parh|read)"), "screen padho",
     lambda m, l: ("pc", "read screen")),
    (re.compile(r"\bocr\b|screen ka text|likha hua padh"), "ocr chalao",
     lambda m, l: ("pc", "ocr screen")),
    (re.compile(r"screen (?:samajh|dekh kar batao|dekho)"), "screen samjho",
     lambda m, l: ("pc", "screen samajh")),

    # ---- volume / brightness ----
    (re.compile(r"(?:volume|awaaz|awaz|sound)[\s:]*(\d{1,3})\b"), "volume 50",
     lambda m, l: ("pc", "volume " + m.group(1))),
    (re.compile(r"(?:volume|awaaz|awaz|sound)[^\d]{0,12}(?:tez|badha|barhao|up|full)"),
     "awaaz tez karo", lambda m, l: ("pc", "volume up")),
    (re.compile(r"(?:volume|awaaz|awaz|sound)[^\d]{0,12}(?:kam|down|nees)"),
     "awaaz kam karo", lambda m, l: ("pc", "volume down")),
    (re.compile(r"\bmute\b|awaaz band|awaz band|sound band|khamosh kar"),
     "mute karo", lambda m, l: ("pc", "volume mute")),
    (re.compile(r"brightness[\s:]*(\d{1,3})\b"), "brightness 70",
     lambda m, l: ("pc", "brightness " + m.group(1))),
    (re.compile(r"(?:brightness|roshni|screen ki roshni)[^\d]{0,12}(?:tez|badha|barhao|up)"),
     "brightness tez karo", lambda m, l: ("pc", "brightness up")),
    (re.compile(r"(?:brightness|roshni|screen ki roshni)[^\d]{0,12}(?:kam|down)"),
     "brightness kam karo", lambda m, l: ("pc", "brightness down")),

    # ---- apps / windows ----
    (re.compile(r"notepad|note pad"), "notepad kholo",
     lambda m, l: ("pc", "run exe notepad")),
    (re.compile(r"calculator|\bcalc\b"), "calculator kholo",
     lambda m, l: ("pc", "run exe calc")),
    (re.compile(r"chrome|browser kholo|browser open"), "chrome kholo",
     lambda m, l: ("pc", "app open chrome")),
    (re.compile(r"youtube(?:\s+(?:kholo|open|chalao))?"), "youtube kholo",
     lambda m, l: ("pc", "web open youtube.com")),
    (re.compile(r"windows (?:list|dikhao|kaunsi|kaun se)"), "windows dikhao",
     lambda m, l: ("pc", "win list")),

    # ---- power ----
    (re.compile(r"shutdown|pc band kar|computer band kar|laptop band kar"),
     "pc band karo", lambda m, l: ("pc", "shutdown")),
    (re.compile(r"\brestart\b|reboot|dobara start"), "restart karo",
     lambda m, l: ("pc", "restart")),
    (re.compile(r"screen (?:off|band)"), "screen off karo",
     lambda m, l: ("pc", "screen off")),
    (re.compile(r"\block\b|lock (?:kar|karo)"), "lock karo",
     lambda m, l: ("pc", "lock")),
    (re.compile(r"\bsleep\b|so jao|sonay ja|suspend"), "sleep",
     lambda m, l: ("pc", "sleep")),

    # ---- cleaning ----
    (re.compile(r"cache (?:saaf|clean|clear)"), "cache saaf karo",
     lambda m, l: ("pc", "cache clean")),
    (re.compile(r"temp(?:orary)? files? (?:saaf|clean|delete|delete karo)"),
     "temp files saaf karo", lambda m, l: ("pc", "temp clean")),
    (re.compile(r"desktop (?:saaf|clean|safai)"), "desktop saaf karo",
     lambda m, l: ("pc", "desktop clean")),
    (re.compile(r"recycle (?:bin )?(?:saaf|khali|clean|empty)"), "recycle bin khali karo",
     lambda m, l: ("pc", "recycle clean")),

    # ---- files ----
    (re.compile(r"^(?:ek |aik )?(.+?)\s*(?:naam se )?file banao$"), "report file banao",
     lambda m, l: ("pc", "file create " + m.group(1).strip())),
    (re.compile(r"^(?:ek |aik )?(.+?)\s*(?:naam ka )?folder banao$"), "test folder banao",
     lambda m, l: ("pc", "folder create " + m.group(1).strip())),

    # ---- typing / mouse ----
    (re.compile(r"^(?:type|likh do|likhdo|likho)\s+(.+)$"), "type salam",
     lambda m, l: ("pc", "type " + m.group(1))),
    (re.compile(r"(?:double )?click karo|click kar do"), "click karo",
     lambda m, l: ("pc", "mouse dclick" if "double" in l else "mouse click")),

    # ---- recording ----
    (re.compile(r"(?:screen )?recording (?:shuru|start|on)"), "recording shuru karo",
     lambda m, l: ("pc", "rec screen 5")),

    # ---- web power (Wave-19/21) ----
    (re.compile(r"\bip address\b|\bip\b"), "mera ip batao",
     lambda m, l: ("wp", "myip")),
    (re.compile(r"^(?:google|search|dhundo|dhoondo|talash)\s*(?:karo|kar do|kardo)?\s*(.+)$"),
     "google karo python automation",
     lambda m, l: ("wp", "smart search " + m.group(1))),
    (re.compile(r"^(.+?)\s+(?:search karo|dhundo|dhoondo)$"), "python automation search karo",
     lambda m, l: ("wp", "smart search " + m.group(1))),
    (re.compile(r"youtube (?:par|pe|on)\s*(.+?)\s*(?:search|dhundo)\s*(?:karo)?$"),
     "youtube pe python tutorials search karo",
     lambda m, l: ("wp", "videos " + m.group(1))),
    (re.compile(r"price (?:check|status)\s*(.*)$"), "price check <url>",
     lambda m, l: ("wp", "price check " + m.group(1)) if m.group(1).strip() else ("wp", "price status")),
    (re.compile(r"^(?:summarize|khulasa)\s+(.+)$"), "summarize <url|text>",
     lambda m, l: ("wp", "summarize " + m.group(1))),
    (re.compile(r"^translate\s+(.+?)\s+to\s+(\S+)\s*$"), "translate salam to english",
     lambda m, l: ("wp", "translate %s to %s" % (m.group(1), m.group(2)))),
]

_APP_OPEN = re.compile(r"^(.{2,40}?)\s*(?:ko\s*)?(?:khol do|kholo|khol|open kar do|open karo|open|launch|chalao|start karo)$")
_FILL_START = re.compile(r"^(?:please|plz|pehle|zara|thoda|mera|meri|mujhe|abhi|jaldi|bhai|ok|theek hai|yaar)\s+")
_FILL_END = re.compile(r"\s+(?:kar do|kardo|krdo|karna hai|karna|kar dena|kar|karo|dedo|de do|do|dena|dijiye|lein|lo|check|status|batao|dekho)$")

_SPLIT = re.compile(r"\s*(?:\baur\b|\bphir\b|\bthen\b|\band then\b|\band\b|,|\u060c|\+|\|)\s*")


def _canon():
    out = []
    for rx, ex, b in PATTERNS:
        out.append((ex, b))
    return out


_CANON = None


def _one(chunk):
    """Ek chunk → dispatch, ya None."""
    t = chunk.strip().lower()
    t = re.sub(r"\s+", " ", t).strip(" ?.!۔")
    if not t or len(t) < 2:
        return None
    prev = None
    while prev != t:
        prev = t
        t = _FILL_START.sub("", t)
        t = _FILL_END.sub("", t).strip()
    if not t:
        return None

    for rx, ex, b in PATTERNS:
        m = rx.search(t)
        if m:
            got = b(m, t)
            if got:
                return got
    global _CANON
    if _CANON is None:
        _CANON = _canon()
    best, best_s = None, 0.0
    tw = set(t.split())
    for ex, b in _CANON:
        s = SequenceMatcher(None, t, ex).ratio()
        ew = set(ex.split())
        if tw and ew:
            s = max(s, len(tw & ew) / len(tw | ew) * 1.05)
        if s > best_s:
            best, best_s = (ex, b), s
    if best and best_s >= 0.60:
        for rx, ex, b in PATTERNS:
            if b is best[1]:
                m = rx.search(t)
                if m:
                    got = b(m, t)
                    if got:
                        return got
                break

    m2 = _APP_OPEN.match(t)
    if m2:
        name = m2.group(1).strip()
        if re.search(r"\.|https?://|www\.", name):
            return ("pc", "web open " + name)
        return ("pc", "app open " + name)
    return None


def nl_exec(text):
    """Plain message → tools. None agar kuch samajh na aaye."""
    t = (text or "").strip()
    if not t or len(t) > 300:
        return None
    if t.lower().startswith(("pc ", "pcauto ", "webpower", "web power")):
        return None
    parts = [p for p in _SPLIT.split(t) if p and p.strip()]
    if not parts:
        return None
    if len(parts) > 6:
        return None
    outs, unknown = [], []
    for p in parts:
        got = _one(p)
        if not got:
            unknown.append(p.strip())
            continue
        kind, cmd = got
        if kind == "say":
            outs.append(("time", cmd))
            continue
        try:
            out = _pc_run(cmd) if kind == "pc" else _wp_run(cmd)
        except Exception as e:
            out = "❌ " + cmd + ": " + str(e)[:120]
        outs.append((cmd, out))
    if not outs:
        return None
    lines = ["🤖 Ho gaya, Hassan Bhai!"]
    for i, (cmd, out) in enumerate(outs, 1):
        body = (out or "").strip()
        lines.append("%d) [%s] %s" % (i, cmd, body.splitlines()[0] if body else "OK"))
        for extra in body.splitlines()[1:4]:
            lines.append("   " + extra)
    if unknown:
        lines.append("⚠️ Ye part samajh nahi aaya: '" + "', '".join(unknown[:3])
                     + "' — thoda aur clear likhein ya 'pc help' dekhein")
    return "\n".join(lines)


if __name__ == "__main__":
    for s in ("battery kitni hai", "salam"):
        print(s, "=>", (nl_exec(s) or "None")[:120])
