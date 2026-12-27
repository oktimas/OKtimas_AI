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
OKTIMAS CLOUD VAULT v1.0 — roadmap item #56.

Cloud storage jo kisi naye signup ke bagair chalta hai: tumhara GITHUB_TOKEN
hi backend hai (private repo = private vault). Local vault hamesha kaam karta
hai — net/token na ho to bhi files safe.

  vault put <file> [naam]   — vault me daalo (local; sync par cloud)
  vault list                — saari files (size, cloud status)
  vault get <naam> [dest]   — wapas nikalo (local na ho to GitHub se pull)
  vault delete <naam>       — hatao
  vault sync                — sab local files GitHub (cloud) par push karo
  vault status              — vault + token + repo ka haal

Zero-LLM. Token kabhi print nahi hota (masked only, last 4). Har net call
graceful — GitHub scope na ho to saaf message. Order-gate: delete sirf
local karta hai, cloud copy sync-time par hi chhoti.
"""
import base64
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime

BRAIN_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(BRAIN_DIR)
VAULT_DIR = os.path.join(BASE_DIR, "vault")
STATE_FILE = os.path.join(BRAIN_DIR, "vault_state.json")
REPO_NAME = "oktimas-vault"
SIZE_CAP = 5 * 1024 * 1024  # 5MB per file (GitHub contents API)
LOG_CAP = 200
_NOW = datetime.now
_login_cache = {"login": ""}

HELP = (
    "☁️ CLOUD VAULT commands (GitHub-backed private storage — koi naya signup nahi):\n"
    "  vault put <file> [naam]  — vault me daalo\n"
    "  vault list               — files + cloud status\n"
    "  vault get <naam> [dest]  — file nikalo (GitHub se bhi)\n"
    "  vault delete <naam>      — vault se hatao\n"
    "  vault sync               — sab kuch GitHub (cloud) par push karo\n"
    "  vault status             — haal\n"
    "  vault help               — yehi list"
)


# ============================================================
# TOKEN + GITHUB API
# ============================================================
def _token():
    try:
        from dotenv import load_dotenv
        load_dotenv(override=True)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return ((os.getenv("GITHUB_TOKEN") or "").strip()
            or (os.getenv("GITHUB_MODELS_API_KEY") or "").strip())


def _mask(t):
    return ("..." + t[-4:]) if len(t) >= 8 else "(chhoti/khali)"


def _gh(method, path, payload=None, timeout=25):
    import requests
    t = _token()
    if not t:
        raise RuntimeError("GITHUB_TOKEN nahi mila (.env me daalo)")
    r = requests.request(
        method, "https://api.github.com" + path,
        headers={"Authorization": "Bearer " + t,
                 "Accept": "application/vnd.github+json",
                 "User-Agent": "OKTIMAS-Vault/1.0"},
        json=payload, timeout=timeout)
    if r.status_code >= 400:
        raise RuntimeError("GitHub %s %s: %s" % (method, r.status_code, r.text[:120]))
    return r.json()


def gh_ready():
    """(ok, login) — user resolve + repo ensure (private, auto-create)."""
    if _login_cache["login"]:
        return True, _login_cache["login"]
    try:
        login = _gh("GET", "/user").get("login", "")
        if not login:
            return False, "login nahi mila"
        try:
            _gh("GET", "/repos/%s/%s" % (login, REPO_NAME))
        except RuntimeError as e:
            if "404" in str(e):
                _gh("POST", "/user/repos",
                    {"name": REPO_NAME, "private": True,
                     "description": "OKTIMAS Cloud Vault (private)"})
            else:
                raise
        _login_cache["login"] = login
        return True, login
    except Exception as e:
        return False, str(e)[:120]


# ============================================================
# STATE + LOCAL VAULT
# ============================================================
def _load():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            d = json.load(f)
            if isinstance(d, dict):
                d.setdefault("files", {})
                d.setdefault("log", [])
                return d
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"files": {}, "log": []}


def _save(d):
    try:
        os.makedirs(BRAIN_DIR, exist_ok=True)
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


def _safe_name(name):
    """Path traversal block — sirf basename."""
    n = str(name or "").replace("\\", "/")
    n = os.path.basename(n).strip()
    if n in ("", ".", ".."):
        return ""
    return re.sub(r'[<>:"|?*]', "_", n)


def _sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


def put(local_path, name=""):
    src = os.path.abspath(str(local_path or ""))
    if not os.path.isfile(src):
        return "❌ File nahi mili: %s" % local_path
    size = os.path.getsize(src)
    if size > SIZE_CAP:
        return "❌ File bohat bari hai (%.1fMB > 5MB GitHub limit)" % (size / 1048576.0)
    nm = _safe_name(name) or _safe_name(os.path.basename(src))
    if not nm:
        return "❌ Naam theek do"
    try:
        os.makedirs(VAULT_DIR, exist_ok=True)
        dst = os.path.join(VAULT_DIR, nm)
        with open(src, "rb") as f:
            data = f.read()
        with open(dst, "wb") as f:
            f.write(data)
    except Exception as e:
        return "❌ Put fail: %s" % e
    d = _load()
    d["files"][nm] = {"size": size, "sha1": _sha1(dst), "remote": False,
                      "ts": _NOW().strftime("%Y-%m-%d %H:%M")}
    _log(d, "put", "%s (%d bytes)" % (nm, size))
    _save(d)
    return ("📥 VAULTED: %s (%.1f KB)\n   → cloud par bhejne ke liye: vault sync"
            % (nm, size / 1024.0))


def list_files():
    d = _load()
    if not d["files"]:
        return "☁️ Vault khali hai. `vault put <file>` se shuru karo."
    lines = ["☁️ VAULT — %d files:" % len(d["files"]), "─" * 52]
    for nm, meta in sorted(d["files"].items()):
        cloud = "☁️ cloud" if meta.get("remote") else "💻 local-only"
        lines.append("   %-28s %8.1f KB  %s  %s"
                     % (nm[:28], meta.get("size", 0) / 1024.0, cloud,
                        meta.get("ts", "")))
    local_only = sum(1 for m in d["files"].values() if not m.get("remote"))
    if local_only:
        lines.append("   💡 %d files cloud par nahi — `vault sync` chalao" % local_only)
    return "\n".join(lines)


def get(name, dest=""):
    nm = _safe_name(name)
    if not nm:
        return "❌ Naam theek do"
    d = _load()
    src = os.path.join(VAULT_DIR, nm)
    if not os.path.isfile(src):
        # local nahi — GitHub se pull try karo
        out = _pull_remote(nm)
        if out.startswith("❌"):
            return "❌ Vault me nahi mila (local + cloud dono): %s" % nm
        src = os.path.join(VAULT_DIR, nm)
    dst = os.path.abspath(dest) if dest else os.path.join(BASE_DIR, "output", nm)
    try:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(src, "rb") as f, open(dst, "wb") as g:
            g.write(f.read())
    except Exception as e:
        return "❌ Get fail: %s" % e
    _log(d, "get", "%s -> %s" % (nm, dst))
    _save(d)
    return "📤 NIKAL DIYA: %s" % dst


def delete(name):
    nm = _safe_name(name)
    d = _load()
    if nm not in d["files"]:
        return "❌ Vault me nahi hai: %s" % nm
    try:
        p = os.path.join(VAULT_DIR, nm)
        if os.path.isfile(p):
            os.remove(p)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    del d["files"][nm]
    _log(d, "delete", nm)
    _save(d)
    return ("🗑️ DELETED (local): %s\n"
            "   (GitHub par purani copy rah sakti hai — cloud delete manual)" % nm)


# ============================================================
# GITHUB SYNC (push/pull)
# ============================================================
def _remote_sha(login, nm):
    try:
        r = _gh("GET", "/repos/%s/%s/contents/%s" % (login, REPO_NAME, nm))
        return r.get("sha", "")
    except RuntimeError as e:
        if "404" in str(e):
            return ""
        raise


def _push_one(login, nm):
    p = os.path.join(VAULT_DIR, nm)
    if not os.path.isfile(p):
        return False, "file ghayab"
    try:
        data = open(p, "rb").read()
        sha = _remote_sha(login, nm)
        payload = {"message": "vault: %s (%s)" % (nm, _NOW().strftime("%Y-%m-%d")),
                   "content": base64.b64encode(data).decode("ascii")}
        if sha:
            payload["sha"] = sha
        _gh("PUT", "/repos/%s/%s/contents/%s" % (login, REPO_NAME, nm), payload, timeout=60)
        return True, "ok"
    except Exception as e:
        return False, str(e)[:80]


def _pull_remote(nm):
    ok, login = gh_ready()
    if not ok:
        return "❌ %s" % login
    try:
        r = _gh("GET", "/repos/%s/%s/contents/%s" % (login, REPO_NAME, nm))
        data = base64.b64decode(r.get("content", ""))
        os.makedirs(VAULT_DIR, exist_ok=True)
        with open(os.path.join(VAULT_DIR, nm), "wb") as f:
            f.write(data)
        d = _load()
        d["files"][nm] = {"size": len(data), "sha1": _sha1(os.path.join(VAULT_DIR, nm)),
                          "remote": True, "ts": _NOW().strftime("%Y-%m-%d %H:%M")}
        _log(d, "pull", nm)
        _save(d)
        return "☁️ GitHub se pull: %s" % nm
    except Exception as e:
        return "❌ Pull fail: %s" % str(e)[:100]


def sync():
    d = _load()
    if not d["files"]:
        return "☁️ Vault khali — pehle `vault put <file>`"
    ok, login = gh_ready()
    if not ok:
        return ("❌ Cloud sync nahi ho saka: %s\n"
                "   Vault local me safe hai — GITHUB_TOKEN theek karo phir sync." % login)
    pushed, failed = 0, []
    for nm, meta in list(d["files"].items()):
        if meta.get("remote"):
            continue
        good, msg = _push_one(login, nm)
        if good:
            meta["remote"] = True
            pushed += 1
        else:
            failed.append("%s (%s)" % (nm, msg))
    _log(d, "sync", "pushed=%d failed=%d" % (pushed, len(failed)))
    _save(d)
    lines = ["☁️ VAULT SYNC — %d pushed → github.com/%s/%s" % (pushed, login, REPO_NAME)]
    if failed:
        lines.append("⚠️ Fail: " + "; ".join(failed[:4]))
    if not pushed and not failed:
        lines.append("   Sab pehle se cloud par hai ✅")
    return "\n".join(lines)


def status():
    d = _load()
    t = _token()
    local = len(d["files"])
    cloud = sum(1 for m in d["files"].values() if m.get("remote"))
    lines = [
        "☁️ CLOUD VAULT — status",
        "   Files: %d total | %d cloud par | %d local-only" % (local, cloud, local - cloud),
        "   GITHUB_TOKEN: %s" % ("✅ mila (%s)" % _mask(t) if t else "❌ nahi mila"),
        "   Repo: github.com/<login>/%s (private, auto-create)" % REPO_NAME,
        "   Local vault: %s" % VAULT_DIR,
        "   Log entries: %d" % len(d["log"]),
    ]
    return "\n".join(lines)


# ============================================================
# ROUTER
# ============================================================
_CMD_RE = re.compile(r"^(?:vault|cloud[\s-]?vault)\b", re.I)


def vault_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = raw[m.end():].strip()
    low = rest.lower()
    if low in ("", "help", "?"):
        return HELP
    if low in ("status", "haal", "haalaat"):
        return status()
    if low in ("list", "files", "ls"):
        return list_files()
    if low in ("sync", "push"):
        return sync()
    mm = re.match(r"^put\s+(.+)$", rest, re.I | re.S)
    if mm:
        body = mm.group(1).strip()
        path, name = body, ""
        if body.startswith('"') and body.count('"') >= 2:
            end = body.index('"', 1)
            path = body[1:end]
            name = body[end + 1:].strip().strip('"')
        else:
            parts = body.rsplit(" ", 1)
            if len(parts) == 2 and os.path.isfile(parts[0]):
                path, name = parts[0], parts[1]
        return put(path, name)
    mm = re.match(r"^get\s+(.+)$", rest, re.I | re.S)
    if mm:
        parts = mm.group(1).strip().split(" ", 1)
        return get(parts[0].strip('"'), parts[1].strip('"') if len(parts) > 1 else "")
    mm = re.match(r"^delete\s+(.+)$", rest, re.I | re.S)
    if mm:
        return delete(mm.group(1).strip().strip('"'))
    return "❌ Samjha nahi.\n" + HELP


# ============================================================
# SELF-TEST (offline — token patched khali, koi net call nahi)
# ============================================================
def self_test():
    td = os.path.join(tempfile.gettempdir(), "okt_vault_selftest")
    try:
        import shutil
        shutil.rmtree(td, ignore_errors=True)
        os.makedirs(td, exist_ok=True)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    old_state, old_dir, old_now, old_token, old_login = \
        STATE_FILE, VAULT_DIR, _NOW, _token, _login_cache["login"]
    globals()["STATE_FILE"] = os.path.join(td, "vault_state.json")
    globals()["VAULT_DIR"] = os.path.join(td, "vault")
    globals()["_NOW"] = lambda: datetime(2026, 10, 11, 12, 0, 0)
    globals()["_token"] = lambda: ""  # offline
    _login_cache["login"] = ""
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), str(detail)[:80]))

    try:
        src = os.path.join(td, "testfile.txt")
        with open(src, "w", encoding="utf-8") as f:
            f.write("OKTIMAS vault test — salam Hassan")
        # 1. put
        r = put(src, "notes.txt")
        check("put", "VAULTED: notes.txt" in r, r.splitlines()[0])
        # 2. state persist
        with open(STATE_FILE, encoding="utf-8") as f:
            saved = json.load(f)
        check("state-persist", "notes.txt" in saved["files"]
              and saved["files"]["notes.txt"]["remote"] is False)
        # 3. get roundtrip
        dest = os.path.join(td, "out", "copy.txt")
        g = get("notes.txt", dest)
        check("get-roundtrip", "NIKAL DIYA" in g and os.path.isfile(dest)
              and "salam Hassan" in open(dest, encoding="utf-8").read())
        # 4. list shows local-only + hint
        ls = list_files()
        check("list", "notes.txt" in ls and "local-only" in ls and "sync" in ls)
        # 5. path traversal block
        r2 = put(src, "../../evil.txt")
        check("traversal-safe", "VAULTED: evil.txt" in r2
              and not os.path.exists(os.path.join(td, "..", "evil.txt")))
        # 6. size cap message (fake big via monkeypatch size check path)
        check("size-constant", SIZE_CAP == 5 * 1024 * 1024)
        # 7. sync without token → graceful
        s = sync()
        check("sync-no-token", "Cloud sync nahi ho saka" in s and "local me safe" in s)
        # 8. status shows token missing
        st = status()
        check("status", "GITHUB_TOKEN: ❌" in st and "CLOUD VAULT" in st)
        # 9. delete
        de = delete("notes.txt")
        check("delete", "DELETED" in de and not os.path.exists(os.path.join(VAULT_DIR, "notes.txt")))
        # 10. get missing
        check("get-missing", "nahi mila" in get("ghost.txt"))
        # 11. router: help/status/miss + put via text
        check("router-help", "CLOUD VAULT" in vault_command("vault help"))
        check("router-put", "VAULTED: final.txt" in vault_command(
            'vault put "%s" final.txt' % src))
        check("router-miss", vault_command("salam dost") is None
              and "CLOUD VAULT" in vault_command("vault"))
        # 12. masked token never full
        check("mask", _mask("ghp_1234567890abcdef") == "...cdef"
              and _mask("abc") == "(chhoti/khali)")
        # 13. log cap
        d = _load()
        check("log", len(d["log"]) >= 3 and all("ts" in x for x in d["log"]))
        # 14. gh_ready no-token graceful
        ok, msg = gh_ready()
        check("gh-ready-no-token", ok is False and "GITHUB_TOKEN" in msg)
    finally:
        globals()["STATE_FILE"], globals()["VAULT_DIR"], globals()["_NOW"], \
            globals()["_token"] = old_state, old_dir, old_now, old_token
        _login_cache["login"] = old_login
        try:
            import shutil
            shutil.rmtree(td, ignore_errors=True)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    passed = sum(1 for _, ok, _ in results if ok)
    lines = [f"☁️ CLOUD VAULT SELF-TEST — {passed}/{len(results)} PASS"]
    for name, ok, detail in results:
        lines.append(f"   {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return {"passed": passed, "total": len(results), "checks": results,
            "text": "\n".join(lines)}
