"""
OKTIMAS EMAIL WATCH v1.0 — trigger (sirf Hassan par ON hota hai)
================================================================
Blueprint area #8 "Next": email-watch trigger.
- tools/imap_inbox.py ke READ-ONLY fetch (BODY.PEEK — read-mark NAHI
  hota) ko use karta hai; inbox kuch bhi change nahi karta.
- OFF by default: state file brain/email_watch.json {'on': False, ...}.
  ON karne sirf Hassan ka explicit 'proactive emailwatch on' jaise
  order se hota hai (approval_system gate).
- Naye UIDs par keyword filter (chaho to) — match par:
  1) proactive event-log entry
  2) skill_packs/automation.dispatch("email_labeled", payload) —
     if-this-then-that JSON rules (listeners pehle se ready)
Pura network-free core testable hai (diff_uids, keyword_match).
"""
import os
import json
import time

# --- silent-failure logging (auto-added) ---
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


STATE_FILE = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "brain", "email_watch.json")
POLL_GAP = 300          # sweeps ke beech min 5 min
MAX_SEEN = 300          # uid memory rolling
MAX_DISPATCH = 5        # ek sweep mein max events
DEFAULT_KWS = ("invoice", "otp", "pin", "payment", "bill")


def _load_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return d
    except Exception as e:
        _sf_log(__file__, 0, e)
    return {"on": False, "keywords": [], "seen": [], "last": 0.0,
            "fails": 0}


def _save_state(d):
    try:
        d["seen"] = list(d.get("seen", []))[-MAX_SEEN:]
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    except Exception as e:
        _sf_log(__file__, 0, e)


# ---------------- pure core (offline-testable) ----------------
def diff_uids(seen, uids):
    """Naye uids (seen list mein nahi) — order preserved, duplicates
    khud se beetate hain (same sweep mein ek uid ek dafa hi fired)."""
    seen = {str(x) for x in (seen or [])}
    out = []
    for u in (uids or []):
        s = str(u)
        if s not in seen:
            out.append(s)
            seen.add(s)
    return out


def keyword_match(entry, kws):
    """subject/from keyword se match (khali list = sab pass)."""
    hay = (str((entry or {}).get("subject", "")) + " " +
           str((entry or {}).get("from", ""))).casefold()
    kws = [str(k).casefold() for k in (kws or []) if str(k).strip()]
    if not kws:
        return True
    return any(k in hay for k in kws)


def should_sweep(state, now):
    """Time-gap gate (pure): POLL_GAP beeta ho to hi net chhaoo."""
    if not state.get("on"):
        return False
    return now - float(state.get("last", 0.0)) >= POLL_GAP


# ---------------- live sweep (network — sirf ON ho to) ----------------
def sweep(state=None):
    """Naye emails → events + automation rules. Returns short text (ya '')."""
    st = state or _load_state()
    if not should_sweep(st, time.time()):
        return ""
    st["last"] = time.time()
    _save_state(st)
    try:
        from tools import imap_inbox
        rows, fails = imap_inbox._collect_headers(15)
    except Exception as e:
        st["fails"] = int(st.get("fails", 0)) + 1
        _save_state(st)
        # pehli failure hi dikhe (user ko ek dafa khabar)
        if int(st.get("fails", 0)) <= 1:
            return f"⚠️ email-watch IMAP fail: {str(e)[:100]}"
        _sf_log(__file__, 0, e)
        return ""
    uids = [r.get("uid", "") for r in rows]
    new = diff_uids(st.get("seen", []), uids)
    st["seen"] = (st.get("seen", []) + uids)[-MAX_SEEN:]
    _save_state(st)
    ready = [r for r in rows if str(r.get("uid", "")) in set(new)
             and keyword_match(r, st.get("keywords", []))]
    fired = 0
    lines = []
    for r in ready[:MAX_DISPATCH]:
        fired += 1
        payload = {"uid": r.get("uid"), "from": r.get("from"),
                   "subject": r.get("subject"), "date": r.get("date"),
                   "event": "email_labeled"}
        try:
            from brain.skill_packs.automation import dispatch
            dispatch("email_labeled", payload)
        except Exception as e:
            _sf_log(__file__, 0, e)
        try:
            from brain import proactive_engine as pe
            pe._log_event("email_new", f"📧 NEW: {r.get('subject', '?')}"
                          f" — {r.get('from', '?')[:40]}", "info")
        except Exception as e:
            _sf_log(__file__, 0, e)
        lines.append(f"  • {r.get('subject', '?')[:60]} — "
                     f"{r.get('from', '?')[:40]}")
    if fails:
        _sf_log(__file__, 0, f"{fails} header fetch fail")
    return (f"📧 EMAIL-WATCH: {len(new)} new, {fired} passed filter."
            + ("\n" + "\n".join(lines) if lines else ""))


# ---------------- router ----------------
def command(text=""):
    st = _load_state()
    t = str(text or "").strip().lower()
    if t in ("", "status"):
        kws = ", ".join(st.get("keywords", [])) or "(sab emails)"
        return (f"📧 EMAIL WATCH: {'ON ✅' if st.get('on') else 'OFF'} "
                f"| keywords: {kws} | seen {len(st.get('seen', []))} uids"
                f"{' | fails: ' + str(st.get('fails', 0)) if st.get('fails') else ''}"
                f"\n   'proactive emailwatch on' | 'off' | "
                f"on invoice,bill jaise keywords")
    if t == "off":
        st["on"] = False
        _save_state(st)
        return "📧 EMAIL WATCH OFF — net check khatam (safety)".replace(
            "email-watch IMAP", "email watch")
    if t.startswith("on"):
        st["on"] = True
        rest = t.partition("on")[2].replace("|", ",").replace(" ", "")
        kws = [k for k in rest.split(",") if k]
        if kws:
            st["keywords"] = kws[:20]
        _save_state(st)
        return (f"📧 EMAIL WATCH ON — keywords: "
                f"{', '.join(st['keywords']) if kws else '(sab emails)'}"
                f"\n   IMAP .env se aate hain (files/imap_inbox.py)")
    return command("status")


if __name__ == "__main__":
    print(command(""))
