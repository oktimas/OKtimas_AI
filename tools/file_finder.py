"""
OKTIMAS FILE FINDER v1.0 — PERMISSION-GATED, READ-ONLY
======================================================================
Blueprint lines 25 + 35: "User file search: permission ke saath apne
documents mein dhoondhna" + "Cloud storage search and file operations".
Desktop OneDrive me hai = cloud search bhi yehi karta hai.

SAFETY:
  - READ-ONLY: kabhi delete/modify nahi (sirf dhoondho aur batao).
  - CONSENT-GATE: pehli baar `file allow` chahiye (brain/file_consent.json).
  - Scoped roots: Desktop/Documents/Downloads/Pictures/Videos/Music/OneDrive
    ONLY — system dirs (Windows/Program Files/AppData) me kabhi nahi.
  - Walk limits: max 40k files, 20 sec, depth 8 — DoS-safe.

Router (file_finder_command):
  file allow | file revoke | file status
  find file <name-pattern>
  find text <query>           (file ke andar content search)
  find recent [n=20]          (aaj/1 ghanta/kal modified)
  find big [n=10]             (sab se bari files)
  find folder <name>
"""
import os
import re
import json
import time
import datetime

_CONSENT_FILE = os.path.join(os.path.dirname(__file__), "..", "brain",
                             "file_consent.json").replace("..\\", "")
if not os.path.isdir(os.path.dirname(_CONSENT_FILE)):
    _CONSENT_FILE = os.path.join("brain", "file_consent.json")

_HOME = os.path.expanduser("~")
_ROOTS = [os.path.join(_HOME, r) for r in
          ("Desktop", "Documents", "Downloads", "Pictures", "Videos", "Music")]
_ONEDRIVE = os.environ.get("OneDrive") or os.path.join(_HOME, "OneDrive")
if os.path.isdir(_ONEDRIVE) and _ONEDRIVE not in _ROOTS:
    _ROOTS.append(_ONEDRIVE)

_MAX_FILES = 40000
_MAX_SECONDS = 20
_MAX_DEPTH = 8
_SKIP_DIRS = {"node_modules", "__pycache__", ".git", ".venv", "venv",
              "$RECYCLE.BIN", "System Volume Information"}


def _consent():
    try:
        with open(_CONSENT_FILE, encoding="utf-8") as f:
            return bool(json.load(f).get("allowed"))
    except Exception:
        return False


def _set_consent(v):
    os.makedirs(os.path.dirname(_CONSENT_FILE), exist_ok=True)
    tmp = _CONSENT_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"allowed": v,
                   "ts": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}, f)
    os.replace(tmp, _CONSENT_FILE)


def _walk_files():
    """Yield (path, size, mtime) — limits ke andar, scoped roots only."""
    n = 0
    t0 = time.time()
    for root_dir in _ROOTS:
        if not os.path.isdir(root_dir):
            continue
        base_depth = root_dir.rstrip(os.sep).count(os.sep)
        for dirpath, dirnames, filenames in os.walk(root_dir):
            dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS]
            if dirpath.count(os.sep) - base_depth >= _MAX_DEPTH:
                dirnames[:] = []
            for fn in filenames:
                n += 1
                if n > _MAX_FILES or time.time() - t0 > _MAX_SECONDS:
                    return
                try:
                    p = os.path.join(dirpath, fn)
                    st = os.stat(p)
                    yield p, st.st_size, st.st_mtime
                except OSError:
                    continue


def _fmt_size(b):
    for unit in ("B", "KB", "MB", "GB"):
        if b < 1024 or unit == "GB":
            return f"{b:.1f} {unit}" if unit != "B" else f"{b} B"
        b /= 1024
    return f"{b:.1f} GB"


def _fmt_age(ts):
    delta = time.time() - ts
    if delta < 3600:
        return f"{int(delta // 60)} min pehle"
    if delta < 86400:
        return f"{int(delta // 3600)} ghante pehle"
    return f"{int(delta // 86400)} din pehle"


def find_by_name(pattern):
    rx = re.compile(re.escape(pattern), re.I)
    hits = []
    for p, size, mt in _walk_files():
        if rx.search(os.path.basename(p)):
            hits.append((p, size, mt))
            if len(hits) >= 50:
                break
    if not hits:
        return f"📭 '{pattern}' nahi mila (scoped roots: Desktop/Documents/Downloads/Pictures/Videos/Music/OneDrive)."
    hits.sort(key=lambda h: -h[2])
    lines = [f"🔍 FILE SEARCH '{pattern}' — {len(hits)} match(es):", "─" * 50]
    for p, size, mt in hits[:25]:
        lines.append(f"  📄 {os.path.basename(p)} ({_fmt_size(size)}, {_fmt_age(mt)})")
        lines.append(f"     {p}")
    return "\n".join(lines)


def find_recent(n=20, hours=24):
    cutoff = time.time() - hours * 3600
    hits = [(p, size, mt) for p, size, mt in _walk_files() if mt >= cutoff]
    hits.sort(key=lambda h: -h[2])
    lines = [f"🕐 RECENTLY MODIFIED (last {hours}h) — top {min(n, len(hits))}:", "─" * 50]
    for p, size, mt in hits[:n]:
        lines.append(f"  📄 {os.path.basename(p)} ({_fmt_size(size)}, {_fmt_age(mt)})")
        lines.append(f"     {p}")
    return "\n".join(lines) if hits else f"📭 Last {hours}h me koi file change nahi hui."


def find_big(n=10):
    hits = sorted(_walk_files(), key=lambda h: -h[1])[:n]
    lines = [f"🐘 SAB SE BARI FILES — top {n}:", "─" * 50]
    for p, size, mt in hits:
        lines.append(f"  📄 {os.path.basename(p)} — {_fmt_size(size)} ({_fmt_age(mt)})")
        lines.append(f"     {p}")
    return "\n".join(lines)


def find_folder(name):
    rx = re.compile(re.escape(name), re.I)
    hits = []
    t0 = time.time()
    for root_dir in _ROOTS:
        if not os.path.isdir(root_dir):
            continue
        for dirpath, dirnames, _f in os.walk(root_dir):
            dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS]
            if time.time() - t0 > 15:
                break
            for d in dirnames:
                if rx.search(d):
                    hits.append(os.path.join(dirpath, d))
                    if len(hits) >= 30:
                        break
    if not hits:
        return f"📭 Folder '{name}' nahi mila."
    lines = [f"📁 FOLDER SEARCH '{name}' — {len(hits)} match(es):", "─" * 50]
    lines += [f"  📂 {h}" for h in hits[:25]]
    return "\n".join(lines)


_TEXT_EXT = {".txt", ".md", ".py", ".json", ".csv", ".log", ".html", ".css",
             ".js", ".ts", ".jsx", ".tsx", ".java", ".c", ".cpp", ".h", ".hpp",
             ".yml", ".yaml", ".xml", ".ini", ".cfg", ".bat", ".sh", ".sql",
             ".rs", ".go", ".php", ".rb", ".toml", ".tex", ".env", ".ps1",
             ".rtf", ".srt", ".vtt", ".ipynb"}
_MAX_TEXT_BYTES = 2 * 1024 * 1024   # 2MB se bari file skip (binary/lock risk)
_MAX_SCAN_FILES = 8000


def find_text(query, n=20):
    """Content search — text files ke ANDAR query dhoondo (read-only, local)."""
    q = str(query).strip().strip('"').strip("'")
    if not q:
        return "❌ Format: find text <query>"
    ql = q.lower()
    hits, scanned = [], 0
    t0 = time.time()
    for p, size, _mt in _walk_files():
        if time.time() - t0 > 18 or len(hits) >= 60 or scanned >= _MAX_SCAN_FILES:
            break
        if os.path.splitext(p)[1].lower() not in _TEXT_EXT or size > _MAX_TEXT_BYTES:
            continue
        scanned += 1
        try:
            with open(p, encoding="utf-8", errors="ignore") as f:
                for i, line in enumerate(f, 1):
                    if ql in line.lower():
                        hits.append((p, i, line.strip()[:120]))
                        break  # ek file ka pehla match kaafi
                    if i > 20000:
                        break
        except Exception:
            continue
    if not hits:
        return (f"📭 '{q}' kisi text file ke andar nahi mila "
                f"({scanned} files scanned, {'%.1f' % (time.time() - t0)}s).")
    hits.sort(key=lambda h: os.path.getmtime(h[0]) if os.path.exists(h[0]) else 0,
              reverse=True)
    lines = [f"🔎 CONTENT SEARCH '{q}' — {len(hits)} file(s) me mila "
             f"({scanned} scanned):", "─" * 50]
    for p, i, snip in hits[:n]:
        lines.append(f"  📄 {os.path.basename(p)} : line {i}")
        lines.append(f"     {p}")
        lines.append(f"     ↳ {snip}")
    return "\n".join(lines)


def status():
    roots = [r for r in _ROOTS if os.path.isdir(r)]
    consent = "✅ allowed (read-only)" if _consent() else "❌ pending — pehle 'file allow' bolo"
    root_lines = "\n".join("     • " + r for r in roots)
    return (f"📁 FILE FINDER — status\n"
            f"   Consent : {consent}\n"
            f"   Mode    : READ-ONLY (kabhi delete/modify nahi)\n"
            f"   Roots   : {len(roots)} scoped\n"
            f"{root_lines}\n"
            f"   Limits  : max {_MAX_FILES} files / {_MAX_SECONDS}s / depth {_MAX_DEPTH}")


def file_finder_command(text=""):
    t = (text or "").strip()
    low = t.lower()
    parts = low.split()
    # Router full-sentence bhejta hai — "find <x>" aur "file status/allow/revoke" prefix strip
    if parts and parts[0] == "find":
        t = t[4:].strip()
        low = t.lower()
        parts = low.split()
    if (len(parts) > 1 and parts[0] == "file"
            and parts[1] in ("allow", "revoke", "status", "ijazat", "band")):
        t = t[4:].strip()
        low = t.lower()
        parts = low.split()
    if parts and parts[0] in ("allow", "ijazat", "yes"):
        _set_consent(True)
        return ("✅ File search ki IJAZAT mili (read-only, scoped roots).\n"
                "   Ab chalao: find file <name> | find recent | find big | find folder <name>")
    if parts and parts[0] in ("revoke", "band", "no"):
        _set_consent(False)
        return "🚫 File search ki ijazat wapas le li gayi."
    if parts and parts[0] == "status":
        return status()
    if parts and parts[0] == "recent":
        if not _consent():
            return "🔒 Pehle ijazat do: 'file allow' (read-only search, kuch modify nahi hota)."
        hours = 24
        if len(parts) > 1:
            if parts[1].isdigit():
                return find_recent(int(parts[1]))
            if parts[1].endswith("h") and parts[1][:-1].isdigit():
                hours = int(parts[1][:-1])
        return find_recent(20, hours)
    if parts and parts[0] == "big":
        if not _consent():
            return "🔒 Pehle ijazat do: 'file allow' (read-only search)."
        n = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 10
        return find_big(n)
    if parts and parts[0] == "folder":
        if not _consent():
            return "🔒 Pehle ijazat do: 'file allow' (read-only search)."
        return find_folder(t[6:].strip())
    if parts and parts[0] in ("text", "grep", "content"):
        if not _consent():
            return "🔒 Pehle ijazat do: 'file allow' (read-only search)."
        return find_text(t[len(parts[0]):].strip())
    if parts and parts[0] == "file":
        q = t[4:].strip()
        if not q:
            return status()
        if not _consent():
            return "🔒 Pehle ijazat do: 'file allow' (read-only search, kuch modify nahi hota)."
        return find_by_name(q)
    return ("📁 FILE FINDER (read-only, consent-gated)\n"
            "─" * 46 +
            "\n  file allow                — ijazat do (sirf ek baar)\n"
            "  find file report.docx     — naam se dhoondo\n"
            "  find text invoice         — file ke andar text dhoondo\n"
            "  find recent [n]           — last 24h modified\n"
            "  find big [n]              — sab se bari files\n"
            "  find folder projects      — folder dhoondo\n"
            "  file status | file revoke\n"
            "🔍 Note: OneDrive folders = cloud search bhi yehi hai.")
