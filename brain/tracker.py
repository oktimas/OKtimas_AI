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
OKTIMAS TRACKER v1.0 — roadmap item #59.

Task/issue tracker jo offline pehle chalta hai, cloud baad me:
  - Local issue DB (brain/tracker_state.json) — hamesha kaam karta hai
  - GitHub Issues sync — GITHUB_TOKEN (vault repo me issues) — jira/linear
    adapter ke liye wahi shape ready (future creds par plug)

  tracker add "title" [| labels]   — naya issue (I-n)
  tracker list [open|doing|done]   — list
  tracker start I-1                — doing
  tracker done I-1 [| note]        — done
  tracker reopen I-1               — wapas open
  tracker note I-1 <text>          — note lagao
  tracker rm I-1                   — hatao
  tracker sync                     — sab unsynced GitHub Issues par bhejo
  tracker status                   — haal

Zero-LLM. _NOW injectable. GitHub helper cloud_vault se (except fallback).
"""
import json
import os
import re
import tempfile
from datetime import datetime

BRAIN_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BRAIN_DIR, "tracker_state.json")
LOG_CAP = 200
_NOW = datetime.now

HELP = (
    "📋 TRACKER commands (local + GitHub Issues sync):\n"
    "  tracker add \"title\" [| labels]   — naya issue (I-1, I-2...)\n"
    "  tracker list [open|doing|done]   — list\n"
    "  tracker start I-1                — doing\n"
    "  tracker done I-1 [| note]        — complete\n"
    "  tracker reopen I-1               — wapas open\n"
    "  tracker note I-1 <text>          — note\n"
    "  tracker rm I-1                   — hatao\n"
    "  tracker sync                     — GitHub Issues par push\n"
    "  tracker status | help"
)


def _load():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            d = json.load(f)
            if isinstance(d, dict):
                d.setdefault("issues", {})
                d.setdefault("seq", 0)
                d.setdefault("log", [])
                return d
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"issues": {}, "seq": 0, "log": []}


def _save(d):
    try:
        fd, tmp = tempfile.mkstemp(dir=BRAIN_DIR, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        os.replace(tmp, STATE_FILE)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _log(d, what, detail):
    d["log"].append({"ts": _NOW().strftime("%Y-%m-%d %H:%M"), "what": what,
                     "detail": str(detail)[:120]})
    d["log"] = d["log"][-LOG_CAP:]


def _find(d, iid):
    iid = str(iid or "").strip().upper()
    if not iid.startswith("I-"):
        iid = "I-" + iid.lstrip("I-")
    return d["issues"].get(iid), iid


def add(title, labels=""):
    t = str(title or "").strip().strip('"').strip("'")
    if not t:
        return "❌ Title do: tracker add \"kaam ka title\""
    d = _load()
    d["seq"] += 1
    iid = "I-%d" % d["seq"]
    d["issues"][iid] = {
        "id": iid, "title": t,
        "labels": [x.strip() for x in str(labels or "").split(",") if x.strip()],
        "status": "open",
        "ts": _NOW().strftime("%Y-%m-%d %H:%M"),
        "gh": 0, "notes": [],
    }
    _log(d, "add", "%s %s" % (iid, t[:60]))
    _save(d)
    return "📋 NAYA ISSUE: %s — %s\n   → tracker start %s kabhi bhi" % (iid, t[:70], iid)


def list_issues(flt=""):
    d = _load()
    flt = str(flt or "").strip().lower()
    issues = list(d["issues"].values())
    if flt in ("open", "doing", "done"):
        issues = [i for i in issues if i["status"] == flt]
    if not issues:
        return "📋 Koi issue nahi%s. `tracker add \"...\"` se shuru karo." % (
            " (%s)" % flt if flt else "")
    mark = {"open": "🔵", "doing": "🟠", "done": "✅"}
    lines = ["📋 TRACKER — %d issues%s:" % (len(issues),
                                            " (%s)" % flt if flt else ""), "─" * 52]
    for i in sorted(issues, key=lambda x: x["id"]):
        gh = " ☁️#%d" % i["gh"] if i.get("gh") else ""
        lab = ("  [%s]" % ",".join(i["labels"])) if i.get("labels") else ""
        lines.append("   %s %s  %-9s %s%s%s"
                     % (mark.get(i["status"], "?"), i["id"], i["status"],
                        i["title"][:44], lab, gh))
    return "\n".join(lines)


def start(iid):
    d = _load()
    it, iid = _find(d, iid)
    if not it:
        return "❌ Issue nahi: %s" % iid
    if it["status"] == "doing":
        return "⚠️ %s pehle se doing hai" % iid
    if it["status"] == "done":
        return "⚠️ %s done hai — pehle: tracker reopen %s" % (iid, iid)
    it["status"] = "doing"
    _log(d, "start", iid)
    _save(d)
    return "🟠 %s ab DOING — %s" % (iid, it["title"][:60])


def done(iid, note=""):
    d = _load()
    it, iid = _find(d, iid)
    if not it:
        return "❌ Issue nahi: %s" % iid
    if it["status"] == "done":
        return "⚠️ %s pehle se done hai" % iid
    prev = it["status"]
    it["status"] = "done"
    if note:
        it["notes"].append({"ts": _NOW().strftime("%Y-%m-%d %H:%M"),
                            "text": str(note)[:300]})
    _log(d, "done", "%s (%s se)" % (iid, prev))
    _save(d)
    return "✅ %s DONE — %s%s" % (iid, it["title"][:60],
                                 "\n   note: " + str(note)[:80] if note else "")


def reopen(iid):
    d = _load()
    it, iid = _find(d, iid)
    if not it:
        return "❌ Issue nahi: %s" % iid
    if it["status"] == "open":
        return "⚠️ %s pehle se open hai" % iid
    it["status"] = "open"
    _log(d, "reopen", iid)
    _save(d)
    return "🔵 %s wapas OPEN" % iid


def note(iid, text):
    d = _load()
    it, iid = _find(d, iid)
    if not it:
        return "❌ Issue nahi: %s" % iid
    txt = str(text or "").strip()
    if not txt:
        return "❌ Note text do: tracker note %s <text>" % iid
    it["notes"].append({"ts": _NOW().strftime("%Y-%m-%d %H:%M"), "text": txt[:300]})
    _log(d, "note", "%s: %s" % (iid, txt[:60]))
    _save(d)
    return "📝 %s par note lag gaya (%d notes)" % (iid, len(it["notes"]))


def rm(iid):
    d = _load()
    it, iid = _find(d, iid)
    if not it:
        return "❌ Issue nahi: %s" % iid
    del d["issues"][iid]
    _log(d, "rm", iid)
    _save(d)
    return "🗑️ %s hata diya (local)" % iid


def show(iid):
    d = _load()
    it, iid = _find(d, iid)
    if not it:
        return "❌ Issue nahi: %s" % iid
    lines = ["📋 %s — %s %s" % (iid, it["status"].upper(), it["title"]),
             "   Banaya: %s" % it["ts"]]
    if it.get("labels"):
        lines.append("   Labels: %s" % ", ".join(it["labels"]))
    if it.get("gh"):
        lines.append("   GitHub: issue #%d" % it["gh"])
    for n in it.get("notes", []):
        lines.append("   📝 [%s] %s" % (n["ts"], n["text"][:90]))
    return "\n".join(lines)


# ============================================================
# GITHUB ISSUES SYNC
# ============================================================
def _gh_issue(title, body, labels):
    """cloud_vault ke _gh se GitHub issue banao — (ok, number|err)."""
    try:
        from brain import cloud_vault as cv
    except Exception as _e:
        return False, "cloud_vault import fail"
    ok, login = cv.gh_ready()
    if not ok:
        return False, login
    try:
        payload = {"title": title, "body": body}
        if labels:
            payload["labels"] = labels
        r = cv._gh("POST", "/repos/%s/%s/issues" % (login, cv.REPO_NAME), payload)
        return True, int(r.get("number", 0))
    except Exception as e:
        return False, str(e)[:100]


def sync():
    d = _load()
    pending = [i for i in d["issues"].values() if not i.get("gh")]
    if not d["issues"]:
        return "📋 Tracker khali — pehle `tracker add \"...\"`"
    if not pending:
        return "☁️ Sab issues pehle se GitHub par sync hain ✅ (%d total)" % len(d["issues"])
    pushed, failed = 0, []
    for it in pending:
        body = "OKTIMAS tracker %s\nStatus: %s\n\nNotes:\n%s" % (
            it["id"], it["status"],
            "\n".join("- %s" % n["text"] for n in it.get("notes", [])) or "-")
        ok, res = _gh_issue(it["title"], body, it.get("labels", []))
        if ok:
            it["gh"] = res
            pushed += 1
        else:
            failed.append("%s (%s)" % (it["id"], res))
            if len(failed) >= 3:
                break
    _log(d, "sync", "pushed=%d failed=%d" % (pushed, len(failed)))
    _save(d)
    lines = ["☁️ TRACKER SYNC — %d issues GitHub par gaye" % pushed]
    if failed:
        lines.append("⚠️ Fail: " + "; ".join(failed[:4]))
        lines.append("   (GITHUB_TOKEN check karo — local DB safe hai)")
    return "\n".join(lines)


def status():
    d = _load()
    by = {"open": 0, "doing": 0, "done": 0}
    gh = 0
    for i in d["issues"].values():
        by[i["status"]] = by.get(i["status"], 0) + 1
        gh += 1 if i.get("gh") else 0
    try:
        from brain import cloud_vault as cv
        t = "✅ mila" if cv._token() else "❌ nahi"
    except Exception as _e:
        t = "?"
    return ("📋 TRACKER STATUS\n"
            "   Issues: %d total — 🔵 %d open | 🟠 %d doing | ✅ %d done\n"
            "   GitHub synced: %d/%d | GITHUB_TOKEN: %s\n"
            "   Log: %d entries" % (len(d["issues"]), by["open"], by["doing"],
                                   by["done"], gh, len(d["issues"]), t, len(d["log"])))


# ============================================================
# ROUTER
# ============================================================
_CMD_RE = re.compile(r"^(?:tracker|issues?)\b\s*", re.I)


def tracker_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = raw[m.end():].strip()
    low = rest.lower()
    if low in ("", "help", "?"):
        return HELP
    if low in ("status", "haal"):
        return status()
    if low in ("sync", "push"):
        return sync()
    if low in ("list", "all"):
        return list_issues()
    mm = re.match(r"^list\s+(\w+)$", low)
    if mm:
        return list_issues(mm.group(1))
    mm = re.match(r"^add\s+(.+)$", rest, re.I | re.S)
    if mm:
        body = mm.group(1).strip()
        labels = ""
        if "|" in body:
            body, labels = [x.strip() for x in body.split("|", 1)]
        return add(body, labels)
    mm = re.match(r"^start\s+(.+)$", rest, re.I)
    if mm:
        return start(mm.group(1))
    mm = re.match(r"^done\s+(.+)$", rest, re.I | re.S)
    if mm:
        body = mm.group(1).strip()
        nt = ""
        if "|" in body:
            body, nt = [x.strip() for x in body.split("|", 1)]
        return done(body, nt)
    mm = re.match(r"^reopen\s+(.+)$", rest, re.I)
    if mm:
        return reopen(mm.group(1))
    mm = re.match(r"^note\s+(\S+)\s+(.+)$", rest, re.I | re.S)
    if mm:
        return note(mm.group(1), mm.group(2))
    mm = re.match(r"^rm\s+(.+)$", rest, re.I)
    if mm:
        return rm(mm.group(1))
    mm = re.match(r"^show\s+(.+)$", rest, re.I)
    if mm:
        return show(mm.group(1))
    return "❌ Samjha nahi.\n" + HELP


# ============================================================
# SELF-TEST (offline — sync token ke bagair graceful)
# ============================================================
def self_test():
    td = os.path.join(tempfile.gettempdir(), "okt_tracker_selftest")
    try:
        import shutil
        shutil.rmtree(td, ignore_errors=True)
        os.makedirs(td, exist_ok=True)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    old_state, old_now = STATE_FILE, _NOW
    globals()["STATE_FILE"] = os.path.join(td, "tracker_state.json")
    globals()["_NOW"] = lambda: datetime(2026, 10, 11, 12, 0, 0)
    # cloud_vault ko offline patch karo — self-test koi real GitHub call na kare
    cv_mod, cv_tok_old, cv_login_old = None, None, None
    try:
        from brain import cloud_vault as cv_mod
        cv_tok_old = cv_mod._token
        cv_login_old = cv_mod._login_cache["login"]
        cv_mod._token = lambda: ""
        cv_mod._login_cache["login"] = ""
    except Exception as _e:
        cv_mod = None
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), str(detail)[:80]))

    try:
        # 1. add + seq
        r1 = add("Login fix karo", "bug,urgent")
        r2 = add("Docs likho")
        d = _load()
        check("add-seq", "I-1" in r1 and "I-2" in r2 and d["seq"] == 2
              and d["issues"]["I-1"]["labels"] == ["bug", "urgent"])
        # 2. list all + filter
        check("list-all", "I-1" in list_issues() and "I-2" in list_issues())
        # 3. start lifecycle
        check("start", "DOING" in start("I-1") and "doing" in start("I-1").lower())
        check("start-twice", "pehle se" in start("I-1"))
        # 4. done lifecycle + note
        check("done", "DONE" in done("I-1", "ab theek hai"))
        check("done-twice", "pehle se" in done("I-1"))
        check("reopen", "OPEN" in reopen("I-1"))
        # 5. invalid transitions
        check("start-invalid", "pehle se" in start("I-1") or "⚠️" in start("I-1"))
        # 6. note + show
        nt = note("I-1", "root cause mila")
        sh = show("I-1")
        check("note-show", "note lag gaya" in nt and "root cause" in sh)
        # 7. filters
        done("I-1")
        check("filter-done", "I-1" in list_issues("done")
              and "I-2" in list_issues("open"))
        # 8. rm
        check("rm", "hata" in rm("I-2") and "I-2" not in _load()["issues"])
        check("rm-missing", "nahi" in rm("I-99"))
        # 9. persist
        with open(STATE_FILE, encoding="utf-8") as f:
            saved = json.load(f)
        check("persist", saved["issues"]["I-1"]["status"] == "done"
              and len(saved["log"]) >= 5)
        # 10. sync no token → graceful (cloud_vault._gh raise)
        s = sync()
        check("sync-graceful", "GitHub" in s and ("Fail" in s or "khali" in s
              or "sync" in s.lower()))
        # 11. status
        check("status", "TRACKER STATUS" in status() and "1 total" in status())
        # 12. router: add/list/done/status/help/miss
        check("router-add", "I-3" in tracker_command('tracker add "Router test"'))
        check("router-list", "I-3" in tracker_command("tracker list"))
        check("router-done", "DONE" in tracker_command("tracker done 3 | via router"))
        check("router-status", "TRACKER STATUS" in tracker_command("tracker status"))
        check("router-help", "TRACKER commands" in tracker_command("tracker help"))
        check("router-miss", tracker_command("salam") is None
              and "TRACKER commands" in tracker_command("tracker"))
        check("router-issue-alias", "I-3" in tracker_command("issue show I-3")
              or "I-3" in tracker_command("issues list"))
    finally:
        globals()["STATE_FILE"], globals()["_NOW"] = old_state, old_now
        if cv_mod is not None:
            cv_mod._token = cv_tok_old
            cv_mod._login_cache["login"] = cv_login_old
        try:
            import shutil
            shutil.rmtree(td, ignore_errors=True)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    passed = sum(1 for _, ok, _ in results if ok)
    lines = [f"📋 TRACKER SELF-TEST — {passed}/{len(results)} PASS"]
    for name, ok, detail in results:
        lines.append(f"   {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return {"passed": passed, "total": len(results), "checks": results,
            "text": "\n".join(lines)}
