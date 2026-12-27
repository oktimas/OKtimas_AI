"""
OKTIMAS CALENDAR ENGINE v1.0 — EVENTS, REMINDERS, DEADLINES
======================================================================
Blueprint lines 33 + 16: "Calendar for events and availability" +
"Deadline awareness: dates aur reminders ko sahi handle karna".

Store: brain/calendar_events.json (atomic writes, OneDrive-safe).
Natural dates: aaj/today, kal/tomorrow, parso, YYYY-MM-DD, "15 dec",
"next monday", "monday". Time: "14:30" / "5pm".

Router (calendar_command):
  calendar add <title> on <date> [at <time>] [deadline|reminder]
  calendar list [date] | calendar today | calendar week
  calendar done <id> | calendar remove <id> | calendar status
Proactive: _m_calendar monitor upcoming 24h events ko watchman batata hai.
"""
import json
import os
import datetime

_FILE = os.path.join(os.path.dirname(__file__), "calendar_events.json")
_MAX_EVENTS = 500

_WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
    "mon": 0, "tue": 1, "tues": 1, "wed": 2, "thu": 3, "thur": 3,
    "fri": 4, "sat": 5, "sun": 6,
    "peer": 1, "jumeraat": 4, "jumma": 5, "hafta": 6, "itwaar": 0,
}
_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    "january": 1, "february": 2, "march": 3, "april": 4, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10,
    "november": 11, "december": 12,
}


def _load():
    try:
        with open(_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save(events):
    tmp = _FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(events[-_MAX_EVENTS:], f, ensure_ascii=False, indent=1)
    os.replace(tmp, _FILE)


def _next_weekday(target_wd, from_date):
    days_ahead = (target_wd - from_date.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7  # "next monday" aaj ho to agli week
    return from_date + datetime.timedelta(days=days_ahead)


def _parse_date(word):
    """Return ISO date string ya None."""
    today = datetime.date.today()
    w = word.lower().strip()
    if w in ("aaj", "today"):
        return today.isoformat()
    if w in ("kal", "tomorrow"):
        return (today + datetime.timedelta(days=1)).isoformat()
    if w == "parso":
        return (today + datetime.timedelta(days=2)).isoformat()
    if w in _WEEKDAYS:
        return _next_weekday(_WEEKDAYS[w], today).isoformat()
    if "next" in w and w.split()[-1] in _WEEKDAYS:
        return None  # multi-word, handled by caller
    try:
        return datetime.date.fromisoformat(w).isoformat()
    except ValueError:
        pass
    parts = w.replace(",", " ").split()
    if len(parts) == 2 and parts[0].isdigit() and parts[1] in _MONTHS:
        try:
            d = datetime.date(today.year, _MONTHS[parts[1]], int(parts[0]))
            if d < today:
                d = datetime.date(today.year + 1, _MONTHS[parts[1]], int(parts[0]))
            return d.isoformat()
        except ValueError:
            return None
    return None


def _parse_date_phrase(text):
    """'next monday' / '15 dec' / multi-word date phrases. Return (iso, remaining)."""
    today = datetime.date.today()
    low = " " + text.lower() + " "
    for wd in ("monday", "tuesday", "wednesday", "thursday", "friday",
               "saturday", "sunday"):
        if f" next {wd} " in low:
            iso = _next_weekday(_WEEKDAYS[wd], today).isoformat()
            rest = text.replace(rest_of(text, f"next {wd}"), "", 1)
            return iso, rest
    toks = text.split()
    # 2-word "d month" phrase (15 dec)
    for i in range(len(toks) - 1):
        if toks[i].isdigit() and toks[i + 1].lower() in _MONTHS:
            d = datetime.date(today.year, _MONTHS[toks[i + 1].lower()], int(toks[i]))
            if d < today:
                d = datetime.date(today.year + 1, _MONTHS[toks[i + 1].lower()], int(toks[i]))
            iso = d.isoformat()
            consumed = f"{toks[i]} {toks[i + 1]}"
            return iso, text.replace(consumed, "", 1)
    for w in toks:
        iso = _parse_date(w)
        if iso:
            return iso, text.replace(w, "", 1)
    return None, text


def rest_of(text, phrase):
    """Case-insensitive substring nikaalo (replace ke liye)."""
    low = text.lower()
    i = low.find(phrase)
    return text[i:i + len(phrase)] if i >= 0 else phrase


def _parse_time(text):
    """'at 14:30' / 'at 5pm' → 'HH:MM'. Return (time, remaining)."""
    low = text.lower()
    for tok in low.split():
        t = tok.strip(",;")
        if "pm" in t or "am" in t:
            digits = t.replace("am", "").replace("pm", "").replace(":", "").strip()
            if digits.isdigit():
                hour = int(digits) if len(digits) <= 2 else int(digits[:-2])
                minute = int(digits[-2:]) if len(digits) > 2 else 0
                if "pm" in t and hour < 12:
                    hour += 12
                if "am" in t and hour == 12:
                    hour = 0
                if 0 <= hour <= 23 and 0 <= minute <= 59:
                    rest = text.replace(tok, "", 1).strip()
                    return f"{hour:02d}:{minute:02d}", rest
        if ":" in t and t.count(":") == 1:
            hh, mm = t.split(":", 1)
            if hh.isdigit() and mm.isdigit():
                h, m = int(hh), int(mm)
                if 0 <= h <= 23 and 0 <= m <= 59:
                    rest = text.replace(tok, "", 1).strip()
                    return f"{h:02d}:{m:02d}", rest
    return None, text


def _parse_kind(text):
    low = text.lower()
    for kind in ("deadline", "reminder"):
        if kind in low:
            return kind, text.lower().replace(kind, "", 1).strip()
    return "event", text


def add_event(text):
    """'meeting ABC on kal at 5pm deadline' style."""
    if not text.strip():
        return "❌ Format: calendar add <title> on <date> [at <time>] [deadline]"
    kind, rest = _parse_kind(text)
    time_, rest = _parse_time(rest)
    iso, title = _parse_date_phrase(rest)
    title = title.replace(" on ", " ").replace(" at ", " ").strip(" ,.-")
    title = " ".join(w for w in title.split() if w.lower() not in ("on", "at"))
    if not iso:
        return ("❌ Date samajh nahi aayi. Formats: aaj | kal | parso | "
                "2026-12-25 | 15 dec | next monday")
    if not title:
        return "❌ Event ka title likho: calendar add client call on kal at 5pm"
    events = _load()
    eid = (max((e["id"] for e in events), default=0) + 1)
    events.append({"id": eid, "title": title[:200], "date": iso,
                   "time": time_, "kind": kind, "done": False,
                   "created": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    _save(events)
    # Conflict detection: same din / same time par pehle se events
    same_day = [e for e in events
                if e["id"] != eid and not e.get("done") and e["date"] == iso]
    clash = [e for e in same_day if time_ and e.get("time") == time_]
    warn = ""
    if clash:
        names = ", ".join(f"#{e['id']} '{e['title'][:30]}'" for e in clash[:3])
        warn = f"\n   ⚠️ CLASH: {iso} {time_} par pehle se: {names}"
    elif same_day:
        names = ", ".join(f"#{e['id']} '{e['title'][:30]}'" for e in same_day[:3])
        warn = f"\n   💡 Usi din ({iso}) ke aur {len(same_day)} event(s): {names}"
    icon = {"deadline": "🎯", "reminder": "🔔", "event": "📅"}[kind]
    return (f"{icon} ADD HO GAYA (#{eid}): '{title}'\n"
            f"   Date: {iso}" + (f" | Time: {time_}" if time_ else "") +
            f" | Kind: {kind}" + warn)


def list_events(date_iso=None, span="all"):
    events = [e for e in _load() if not e.get("done")]
    if not events:
        return "📭 Calendar khali hai. 'calendar add <title> on <date>' se add karo."
    today = datetime.date.today()
    if date_iso:
        events = [e for e in events if e["date"] == date_iso]
        events.sort(key=lambda e: (e["date"], e.get("time") or "99"))
        if not events:
            return f"📭 {date_iso} ko koi event nahi."
        lines = [f"📅 {date_iso} — {len(events)} event(s)", "─" * 46]
        for e in events:
            icon = {"deadline": "🎯", "reminder": "🔔"}.get(e["kind"], "📅")
            lines.append(f"  {icon} #{e['id']}"
                         + (f" [{e['time']}]" if e.get("time") else "") +
                         f" {e['title']} ({e['kind']})")
        return "\n".join(lines)
    elif span == "week":
        limit = today + datetime.timedelta(days=7)
        events = [e for e in events if today.isoformat() <= e["date"] <= limit.isoformat()]
        events.sort(key=lambda e: (e["date"], e.get("time") or "99"))
        if not events:
            return "📭 Agle 7 din me koi event nahi."
        lines = ["📅 AGLE 7 DIN — " + f"{len(events)} event(s)", "─" * 46]
        for e in events:
            icon = {"deadline": "🎯", "reminder": "🔔"}.get(e["kind"], "📅")
            wd = datetime.date.fromisoformat(e["date"]).strftime("%a")
            lines.append(f"  {icon} #{e['id']} [{wd} {e['date']}"
                         + (f" {e['time']}" if e.get("time") else "") +
                         f"] {e['title']} ({e['kind']})")
        return "\n".join(lines)
    else:
        upcoming = [e for e in events if e["date"] >= today.isoformat()]
        past = [e for e in events if e["date"] < today.isoformat()]
        upcoming.sort(key=lambda e: (e["date"], e.get("time") or "99"))
        lines = [f"📅 CALENDAR — {len(upcoming)} upcoming, {len(past)} guzar gaye", "─" * 46]
        for e in upcoming[:20]:
            icon = {"deadline": "🎯", "reminder": "🔔"}.get(e["kind"], "📅")
            d = datetime.date.fromisoformat(e["date"])
            delta = (d - today).days
            when = "AAJ" if delta == 0 else ("KAL" if delta == 1 else f"{delta} din baad")
            overdue_note = ""
            if e["kind"] == "deadline":
                overdue_note = f" ⚠️ {when}" if delta <= 2 else ""
            lines.append(f"  {icon} #{e['id']} [{e['date']}"
                         + (f" {e['time']}" if e.get("time") else "") +
                         f"] {e['title']}{overdue_note}")
        if past:
            lines.append(f"  ... aur {len(past)} purane (guzaar diye) — 'calendar remove' se saaf karo")
        return "\n".join(lines)


def today_events():
    return list_events(date_iso=datetime.date.today().isoformat())


def mark_done(eid):
    events = _load()
    for e in events:
        if e["id"] == eid:
            e["done"] = True
            _save(events)
            return f"✅ #{eid} '{e['title']}' — done/mukammal."
    return f"❌ #{eid} nahi mila — 'calendar list' dekho."


def remove_event(eid):
    events = _load()
    new = [e for e in events if e["id"] != eid]
    if len(new) == len(events):
        return f"❌ #{eid} nahi mila."
    _save(new)
    return f"🗑️ #{eid} calendar se hata diya."


def upcoming_within(hours=24):
    """Proactive engine ke liye: next N hours ke due events."""
    now = datetime.datetime.now()
    out = []
    for e in _load():
        if e.get("done"):
            continue
        try:
            d = datetime.date.fromisoformat(e["date"])
        except ValueError:
            continue
        dt = datetime.datetime.combine(d, datetime.time.fromisoformat(e["time"]) if e.get("time") else datetime.time(9, 0))
        if 0 <= (dt - now).total_seconds() <= hours * 3600:
            out.append(e)
    return out


def status():
    events = [e for e in _load() if not e.get("done")]
    today = datetime.date.today()
    t_today = [e for e in events if e["date"] == today.isoformat()]
    soon = upcoming_within(48)
    return (f"📅 CALENDAR STATUS\n"
            f"   Total pending : {len(events)}\n"
            f"   Aaj           : {len(t_today)}\n"
            f"   48h andar     : {len(soon)}\n"
            f"   Store         : {_FILE}")


def calendar_command(text=""):
    t = (text or "").strip()
    low = t.lower()
    # Router full-sentence bhejta hai ("calendar status") — prefix yahan strip
    if low.startswith("mera calendar"):
        t = t[len("mera calendar"):].strip()
    elif low.startswith("calendar"):
        t = t[len("calendar"):].strip(" :,-.")
    low = t.lower()
    parts = low.split()
    if not t or parts[0] == "status":
        return status()
    if parts[0] == "add":
        return add_event(t[3:].strip())
    if parts[0] in ("list", "all", "dikhao", "dekhao", "show", "batao"):
        return list_events()
    if parts[0] in ("today", "aaj"):
        return today_events()
    if parts[0] == "week":
        return list_events(span="week")
    if parts[0] in ("done", "complete", "mukammal"):
        if len(parts) > 1 and parts[1].lstrip("#").isdigit():
            return mark_done(int(parts[1].lstrip("#")))
        return "❌ Format: calendar done <id>"
    if parts[0] in ("remove", "delete", "hatao"):
        if len(parts) > 1 and parts[1].lstrip("#").isdigit():
            return remove_event(int(parts[1].lstrip("#")))
        return "❌ Format: calendar remove <id>"
    return ("❌ Commands: calendar add <title> on <date> [at <time>] [deadline] | "
            "list | today | week | done <id> | remove <id> | status")
