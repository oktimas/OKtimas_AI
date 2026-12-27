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

"""OKTIMAS WAVE-20 PC AUTOMATION — core (helpers + categories 1-10)."""
import os, re, sys, json, time, math, csv, io, shutil, sqlite3, zipfile, tarfile
import hashlib, hmac, base64, struct, socket, threading, subprocess, random
import urllib.request, urllib.parse
from pathlib import Path
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parent.parent
PCA = ROOT / "brain" / "pca"
PCA.mkdir(parents=True, exist_ok=True)
(PCA / "tmp").mkdir(exist_ok=True)
(PCA / "backups").mkdir(exist_ok=True)
AUDIT_F = PCA / "audit.jsonl"
HIST_F = PCA / "history.jsonl"
PENDING_F = PCA / "pending.json"
TRIG_F = PCA / "triggers.json"
WF_DIR = PCA / "workflows"
WF_DIR.mkdir(exist_ok=True)
CLIP_HIST_F = PCA / "clip_history.json"
STATS_F = PCA / "stats.json"
USAGE_F = PCA / "usage.json"
ROLE_F = PCA / "roles.json"
LOCKS = threading.Lock()

try:
    import pyautogui
    pyautogui.FAILSAFE = False
    pyautogui.PAUSE = 0
except Exception as _e:
    pyautogui = None
try:
    import pyperclip
except Exception as _e:
    pyperclip = None
try:
    import psutil
except Exception as _e:
    psutil = None
try:
    from PIL import Image, ImageGrab, ImageDraw
except Exception as _e:
    Image = ImageGrab = None
try:
    import cv2
    import numpy as np
except Exception as _e:
    cv2 = None
    np = None
try:
    import win32gui, win32con, win32api
except Exception as _e:
    win32gui = win32con = win32api = None
try:
    import mss
except Exception as _e:
    mss = None
try:
    from pypdf import PdfReader, PdfWriter
except Exception as _e:
    PdfReader = PdfWriter = None
try:
    import openpyxl
except Exception as _e:
    openpyxl = None
try:
    import pandas as pd
except Exception as _e:
    pd = None
try:
    from cryptography.fernet import Fernet
    _CK = ROOT / "brain" / "pca.key"
    if not _CK.exists():
        _CK.write_bytes(Fernet.generate_key())
    _FERNET = Fernet(_CK.read_bytes())
except Exception as _e:
    _FERNET = None
try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception as _e:
    FFMPEG = None

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# ---------------- router-injected state ----------------
_BYPASS = False
_REST = ""


class NeedConfirm(Exception):
    pass


def set_ctx(bypass, rest):
    global _BYPASS, _REST
    _BYPASS, _REST = bypass, rest


def now():
    return datetime.now().isoformat(timespec="seconds")


def _ps(code, timeout=60):
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", code],
                           capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return (r.stdout or "").strip() or (r.stderr or "").strip()
    except Exception as e:
        return "ps-error: " + str(e)


def _sh(cmd, timeout=60, cwd=None):
    # v1.0 sandbox gate — strict DENY / standard WARN (audit)
    try:
        from brain import sandbox
        allowed, warn = sandbox.before_shell(cmd if isinstance(cmd, str)
                                             else " ".join(map(str, cmd)))
        if not allowed:
            return warn
    except Exception as e:
        _sf_log(__file__, 0, e)
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           cwd=cwd, shell=isinstance(cmd, str),
                           encoding="utf-8", errors="replace")
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        return out[:4000] if out else "OK (no output)"
    except Exception as e:
        return "run-error: " + str(e)


def _ex(p):
    return str(Path(str(p).strip()).expanduser())


def _home(name=""):
    n = str(name).strip().lower().strip("\\/")
    if not n:
        return Path.home()
    m = {"desktop": Path.home() / "Desktop",
         "downloads": Path.home() / "Downloads",
         "documents": Path.home() / "Documents",
         "pictures": Path.home() / "Pictures",
         "videos": Path.home() / "Videos",
         "music": Path.home() / "Music"}
    return m.get(n, Path(_ex(name)))


def _audit(action, detail="", ok=True):
    try:
        with LOCKS, open(AUDIT_F, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": now(), "role": role(), "action": action,
                                "detail": str(detail)[:300], "ok": ok}, ensure_ascii=False) + "\n")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _hist(cmd, ok, ms, snippet=""):
    global _STATS
    try:
        _STATS["success" if ok else "fail"] = _STATS.get("success" if ok else "fail", 0) + 1
        with LOCKS, open(STATS_F, "w", encoding="utf-8") as f:
            json.dump(_STATS, f)
        with LOCKS, open(HIST_F, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": now(), "cmd": cmd[:200], "ok": bool(ok), "ms": int(ms),
                                "out": str(snippet)[:160]}, ensure_ascii=False) + "\n")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


_STATS = {"success": 0, "fail": 0}


def stats():
    try:
        return json.loads(STATS_F.read_text(encoding="utf-8"))
    except Exception as _e:
        return dict(_STATS)


def _stopped():
    try:
        d = json.loads((ROOT / "brain" / "stop_state.json").read_text(encoding="utf-8"))
        return bool(d.get("stopped"))
    except Exception as _e:
        return False


def role():
    try:
        d = json.loads(ROLE_F.read_text(encoding="utf-8"))
        return d.get("current", os.getenv("OKTIMAS_ROLE", "admin"))
    except Exception as _e:
        return os.getenv("OKTIMAS_ROLE", "admin")


def notify(title, msg=""):
    try:
        code = ("Add-Type -AssemblyName System.Windows.Forms;"
                "$n=New-Object System.Windows.Forms.NotifyIcon;"
                "$n.Icon=[System.Drawing.SystemIcons]::Information;$n.Visible=$true;"
                "$n.ShowBalloonTip(4000,'" + str(title).replace("'", "''") + "','" +
                str(msg).replace("'", "''") + "',[System.Windows.Forms.ToolTipIcon]::Info);"
                "Start-Sleep 5;$n.Dispose()")
        threading.Thread(target=_ps, args=(code,), daemon=True).start()
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def gate(label):
    tok = hashlib.sha1((_REST + now() + str(random.random())).encode()).hexdigest()[:8]
    try:
        d = json.loads(PENDING_F.read_text(encoding="utf-8")) if PENDING_F.exists() else {}
    except Exception as _e:
        d = {}
    d[tok] = {"cmd": _REST, "label": label, "ts": now()}
    with LOCKS, open(PENDING_F, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    _audit("GATE", label, ok=False)
    raise NeedConfirm(tok)


def _g(label):
    if not _BYPASS:
        gate(label)


_THREADS = {}


def start_watch(name, fn):
    t = _THREADS.get(name)
    if t and t.is_alive():
        return "▶ '" + name + "' pehle se chal raha hai"
    t = threading.Thread(target=fn, daemon=True, name=name)
    _THREADS[name] = t
    t.start()
    return "▶ '" + name + "' START (background)"


def _flag(name):
    f = PCA / ("stop_" + name + ".flag")
    if f.exists():
        f.unlink()
        return True
    return False


def stop_watch(name):
    t = _THREADS.pop(name, None)
    if t:
        (PCA / ("stop_" + name + ".flag")).write_text("1", encoding="utf-8")
        return "⏹ '" + name + "' stop signal"
    return "'" + name + "' chal hi nahi raha"


def thread_names():
    return [n for n, t in _THREADS.items() if t.is_alive()]


def _getimg(path):
    im = Image.open(_ex(path))
    im.load()
    return im


def _cred(site):
    try:
        sys.path.insert(0, str(ROOT))
        from brain.safety_vault import vault_get
        v = vault_get(site)
        if isinstance(v, str) and v.startswith("{"):
            return json.loads(v)
        return v
    except Exception as _e:
        return None


def _net_ok():
    try:
        socket.create_connection(("1.1.1.1", 53), timeout=2).close()
        return True
    except Exception as _e:
        return False


def _is_locked():
    import ctypes
    return not ctypes.windll.user32.OpenInputDesktop(0, False, 0x0200)


def _idle_secs():
    import ctypes

    class LII(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
    lii = LII()
    lii.cbSize = ctypes.sizeof(lii)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
    return (ctypes.windll.kernel32.GetTickCount() - lii.dwTime) / 1000


def _fg_is_browser():
    try:
        t = win32gui.GetWindowText(win32gui.GetForegroundWindow()).lower()
        return any(b in t for b in ("chrome", "edge", "firefox"))
    except Exception as _e:
        return False


def _fg_text():
    try:
        from pywinauto import Desktop
        w = Desktop(backend="uia").active_window()
        return w.window_text() + "\n" + "\n".join((c.window_text() or "") for c in w.descendants()[:200])
    except Exception as _e:
        return ""


def _wins():
    out = []

    def cb(h, _):
        t = win32gui.GetWindowText(h)
        if win32gui.IsWindowVisible(h) and t:
            out.append((h, t))
    win32gui.EnumWindows(cb, None)
    return out


def _find_win(q):
    q = str(q).lower()
    if q.startswith("proc:"):
        pname = q[5:]
        for h, t in _wins():
            try:
                _, pid = win32gui.GetWindowThreadProcessId(h)
                if psutil and psutil.Process(pid).name().lower().startswith(pname):
                    return h, t
            except Exception as _e:
                continue
        raise RuntimeError("process ki window nahi mili: " + pname)
    for h, t in _wins():
        if q in t.lower():
            return h, t
    raise RuntimeError("window nahi mili: " + q + " (pc win list dekho)")


def _pfind(name):
    if not psutil:
        return None
    name = name.lower().replace(".exe", "")
    for p in psutil.process_iter(["pid", "name"]):
        if name in (p.info["name"] or "").lower().replace(".exe", ""):
            return p
    return None


def _shot_np():
    with mss.mss() as s:
        return np.array(s.grab(s.monitors[1]))[:, :, :3]


def _backup_before_delete(p):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bp = PCA / "backups" / (stamp + "_" + Path(p).name)
    if Path(p).is_dir():
        shutil.make_archive(str(bp), "zip", p)
        return str(bp) + ".zip"
    shutil.copy2(p, str(bp) + ".bak")
    return str(bp) + ".bak"


# ==================================================== 1. FILE & FOLDER
def f_create(a):
    p = _ex(a[0])
    Path(p).write_text(a[1] if len(a) > 1 else "", encoding="utf-8")
    return "✅ File banai: " + p + " (" + str(os.path.getsize(p)) + " bytes)"


def f_delete(a):
    p = _ex(a[0])
    if not Path(p).exists():
        return "❌ Mojood nahi: " + p
    _g("file delete: " + p)
    bp = _backup_before_delete(p)
    shutil.rmtree(p) if Path(p).is_dir() else os.remove(p)
    return "🗑 Delete (backup liya: " + bp + ")"


def f_rename(a):
    s, d = _ex(a[0]), _ex(a[1])
    os.rename(s, d)
    return "✅ Rename: " + s + " → " + d


def f_copy(a):
    s, d = _ex(a[0]), _ex(a[1])
    shutil.copytree(s, d) if Path(s).is_dir() else shutil.copy2(s, d)
    return "✅ Copy: " + s + " → " + d


def f_move(a):
    s, d = _ex(a[0]), _ex(a[1])
    shutil.move(s, d)
    return "✅ Move: " + s + " → " + d


def f_search(a):
    q = a[0].lower()
    folder = _ex(a[1]) if len(a) > 1 else str(Path.home())
    inside = len(a) > 2 and a[2] == "inside"
    hits = []
    for r, ds, fs in os.walk(folder):
        if len(hits) > 60:
            break
        for n in ds + fs:
            if q in n.lower():
                hits.append(os.path.join(r, n))
            elif inside and n.lower().endswith((".txt", ".py", ".md", ".csv", ".json", ".log", ".html", ".bat", ".ps1")):
                try:
                    fp = os.path.join(r, n)
                    if os.path.getsize(fp) < 3000000 and q in open(fp, encoding="utf-8", errors="ignore").read().lower():
                        hits.append(fp + "  (content)")
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
    return "🔎 " + str(len(hits)) + " mila:\n" + "\n".join(hits[:40])


def f_replace(a):
    old, new = _ex(a[0]), _ex(a[1])
    shutil.rmtree(old) if Path(old).is_dir() else os.remove(old)
    shutil.copy2(new, old)
    return "✅ Replace: " + old + " ← " + new


def f_compress(a):
    src, dst = _ex(a[0]), _ex(a[1] if len(a) > 1 else a[0] + ".zip")
    if dst.endswith((".tar", ".tar.gz")):
        with tarfile.open(dst, "w:gz" if dst.endswith(".gz") else "w") as t:
            t.add(src, arcname=Path(src).name)
    else:
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
            if Path(src).is_dir():
                for r, ds, fs in os.walk(src):
                    for f2 in fs:
                        z.write(os.path.join(r, f2), os.path.relpath(os.path.join(r, f2), os.path.dirname(src)))
            else:
                z.write(src, Path(src).name)
    return "✅ Compress → " + dst + " (" + str(os.path.getsize(dst) // 1024) + " KB)"


def f_extract(a):
    z, dst = _ex(a[0]), _ex(a[1] if len(a) > 1 else str(PCA / "tmp" / (Path(a[0]).stem or "extracted")))
    Path(dst).mkdir(parents=True, exist_ok=True)
    zipfile.ZipFile(z).extractall(dst) if z.endswith(".zip") else tarfile.open(z).extractall(dst)
    return "✅ Extract → " + dst


def f_encrypt(a):
    p = _ex(a[0])
    out = _ex(a[1] if len(a) > 1 else a[0] + ".enc")
    pw = hashlib.sha256((a[2] if len(a) > 2 else "oktimas").encode()).digest()
    nonce = os.urandom(16)
    keyst = hashlib.sha256(pw + nonce).digest()
    data = Path(p).read_bytes()
    Path(out).write_bytes(nonce + bytes(b ^ keyst[i % 32] for i, b in enumerate(data)))
    return "🔒 Encrypt → " + out


def f_decrypt(a):
    p = _ex(a[0])
    out = _ex(a[1] if len(a) > 1 else a[0].replace(".enc", "") + ".dec")
    pw = hashlib.sha256((a[2] if len(a) > 2 else "oktimas").encode()).digest()
    blob = Path(p).read_bytes()
    nonce, body = blob[:16], blob[16:]
    keyst = hashlib.sha256(pw + nonce).digest()
    Path(out).write_bytes(bytes(b ^ keyst[i % 32] for i, b in enumerate(body)))
    return "🔓 Decrypt → " + out


def folder_create(a):
    p = _ex(a[0])
    Path(p).mkdir(parents=True, exist_ok=True)
    return "✅ Folder: " + p


def folder_delete(a):
    p = _ex(a[0])
    if not Path(p).exists():
        return "❌ Mojood nahi"
    _g("folder delete: " + p)
    bp = _backup_before_delete(p)
    shutil.rmtree(p)
    return "🗑 Folder delete (backup: " + bp + ")"


def folder_rename(a):
    return f_rename(a)


def folder_move(a):
    return f_move(a)


def folder_copy(a):
    return f_copy(a)


def folder_monitor(a):
    if a and a[0] == "stop":
        return stop_watch("folder_monitor")
    path = _ex(a[0] if a else str(Path.home() / "Downloads"))

    def _mon():
        snap = {f: os.path.getmtime(os.path.join(r, f)) for r, ds, fs in os.walk(path) for f in fs}
        while not _stopped() and not _flag("folder_monitor"):
            time.sleep(4)
            try:
                new = {f: os.path.getmtime(os.path.join(r, f)) for r, ds, fs in os.walk(path) for f in fs}
                added = set(new) - set(snap)
                gone = set(snap) - set(new)
                chg = {k for k in set(new) & set(snap) if new[k] != snap[k]}
                if added or gone or chg:
                    notify("OKTIMAS Folder Monitor",
                           "Folder change: +" + str(len(added)) + " -" + str(len(gone)) + " ~" + str(len(chg)) + " → " + path)
                    _audit("folder_monitor", path)
                snap = new
            except Exception as _e:
                time.sleep(5)
    return start_watch("folder_monitor", _mon)


def duplicates(a):
    folder = _ex(a[0] if a else str(Path.home() / "Pictures"))
    seen, dups = {}, []
    for r, ds, fs in os.walk(folder):
        for n in fs:
            p = os.path.join(r, n)
            try:
                if os.path.getsize(p) > 20000000:
                    continue
                h = hashlib.md5(open(p, "rb").read()).hexdigest()
                if h in seen:
                    dups.append(p + "  ==  " + seen[h])
                else:
                    seen[h] = p
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return "🧬 " + str(len(dups)) + " duplicates:\n" + "\n".join(dups[:30])


def empty_folders(a):
    folder = _ex(a[0] if a else str(Path.home()))
    found = []
    for r, ds, fs in os.walk(folder):
        if not ds and not fs:
            found.append(r)
    if a and a[-1] == "delete":
        n = 0
        for p in sorted(found, key=len, reverse=True):
            try:
                os.rmdir(p)
                n += 1
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return "🧹 " + str(n) + " khali folder delete"
    return "📂 " + str(len(found)) + " khali folder:\n" + "\n".join(found[:30])


def large_files(a):
    folder = _ex(a[0] if a else str(Path.home()))
    mb = float(a[1]) if len(a) > 1 else 100
    out = []
    for r, ds, fs in os.walk(folder):
        for n in fs:
            p = os.path.join(r, n)
            try:
                s = os.path.getsize(p)
                if s > mb * 1e6:
                    out.append((s, p))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    out.sort(reverse=True)
    return "🐘 " + str(len(out)) + " bari files (>" + str(mb) + "MB):\n" + \
        "\n".join(str(s // 1048576) + "MB  " + p for s, p in out[:25])


def old_files(a):
    folder = _ex(a[0] if a else str(Path.home() / "Downloads"))
    days = float(a[1]) if len(a) > 1 and a[1].replace(".", "").isdigit() else 30
    cut = time.time() - days * 86400
    out = []
    for r, ds, fs in os.walk(folder):
        for n in fs:
            p = os.path.join(r, n)
            try:
                if os.path.getmtime(p) < cut:
                    out.append(p)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    if a and "delete" in a:
        _g("old files delete (" + str(len(out)) + ") in " + folder)
        bp = PCA / "backups" / ("old_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".zip")
        with zipfile.ZipFile(bp, "w") as z:
            for p in out:
                try:
                    z.write(p)
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
        for p in out:
            try:
                os.remove(p)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return "🗑 " + str(len(out)) + " purani file delete (backup: " + str(bp) + ")"
    return "🕰 " + str(len(out)) + " files " + str(days) + " din purani:\n" + "\n".join(out[:30])


def auto_backup(a):
    src = _ex(a[0] if a else str(Path.home() / "Documents"))
    dst = _ex(a[1] if len(a) > 1 else str(PCA / "backups"))
    zp = Path(dst) / ("backup_" + Path(src).name + "_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for r, ds, fs in os.walk(src):
            for f2 in fs:
                fp = os.path.join(r, f2)
                try:
                    if os.path.getsize(fp) < 50000000:
                        z.write(fp, os.path.relpath(fp, src))
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
    return "💾 Backup → " + str(zp) + " (" + str(zp.stat().st_size // 1024) + " KB)"


def auto_restore(a):
    zp, dst = _ex(a[0]), _ex(a[1] if len(a) > 1 else str(Path.home()))
    zipfile.ZipFile(zp).extractall(dst)
    return "✅ Restore " + zp + " → " + dst


_TYPES = {".jpg .jpeg .png .gif .webp .bmp": "Photos", ".mp4 .mkv .avi .mov": "Videos",
          ".mp3 .wav .flac .m4a": "Music", ".pdf .docx .doc .txt .xlsx .pptx .csv": "Documents",
          ".zip .rar .7z .tar.gz": "Archives", ".exe .msi .bat": "Apps", ".py .js .html .css .json": "Code"}


def organize(a):
    folder = _home(a[0] if a else "downloads")
    by = a[1] if len(a) > 1 and a[1] in ("type", "date") else "type"
    moved = 0
    for p in Path(folder).iterdir():
        if p.is_dir():
            continue
        if by == "date":
            sub = datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m")
        else:
            ext = p.suffix.lower()
            sub = "Other"
            for k, v in _TYPES.items():
                if ext in k.split():
                    sub = v
                    break
        d = Path(folder) / sub
        d.mkdir(exist_ok=True)
        try:
            shutil.move(str(p), str(d / p.name))
            moved += 1
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return "🗂 " + str(moved) + " files organize (" + by + ") → " + str(folder)


def organize_date(a):
    rest = [a[0] if a else "downloads", "date"]
    return organize(rest)


# ==================================================== 2. MOUSE
def _pa():
    if not pyautogui:
        raise RuntimeError("pyautogui nahi hai")
    return pyautogui


def m_click(a):
    x = int(a[0]) if a else None
    y = int(a[1]) if len(a) > 1 else None
    _pa().click(x=x, y=y)
    return "🖱 Left click @ " + str((x, y) if x else "current")


def m_dclick(a):
    _pa().doubleClick(x=int(a[0]) if a else None, y=int(a[1]) if len(a) > 1 else None)
    return "🖱 Double click"


def m_rclick(a):
    _pa().rightClick(x=int(a[0]) if a else None, y=int(a[1]) if len(a) > 1 else None)
    return "🖱 Right click"


def m_mclick(a):
    _pa().middleClick()
    return "🖱 Middle click"


def m_hold(a):
    dur = float(a[0]) if a else 1.0
    _pa().mouseDown()
    time.sleep(dur)
    _pa().mouseUp()
    return "🖱 Hold " + str(dur) + "s"


def m_drag(a):
    _pa().dragTo(int(a[2]), int(a[3]), duration=0.6, button="left")
    return "🖱 Drag (" + a[0] + "," + a[1] + ") → (" + a[2] + "," + a[3] + ")"


def m_move(a):
    _pa().moveTo(int(a[0]), int(a[1]), duration=0.25)
    return "🖱 Move → (" + a[0] + "," + a[1] + ")"


def scroll_up(a):
    _pa().scroll(int(a[0]) if a else 400)
    return "🖱 Scroll up"


def scroll_down(a):
    _pa().scroll(-int(a[0]) if a else -400)
    return "🖱 Scroll down"


def scroll_left(a):
    _pa().hscroll(-(int(a[0]) if a else 300))
    return "🖱 Scroll left"


def click_at(a):
    _pa().click(int(a[0]), int(a[1]))
    return "🖱 Click @ (" + a[0] + "," + a[1] + ")"


def click_image(a):
    tmpl = np.array(_getimg(a[0]).convert("RGB"))
    scr = _shot_np()
    res = cv2.matchTemplate(scr, tmpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    if mx < 0.72:
        return "❌ Image nahi mili (best match " + format(mx, ".0%") + ")"
    _pa().click(loc[0] + tmpl.shape[1] // 2, loc[1] + tmpl.shape[0] // 2)
    return "🖱 Image click (" + format(mx, ".0%") + " match) @ " + str(loc)


def click_text(a):
    try:
        from pywinauto import Desktop
        for w in Desktop(backend="uia").windows():
            try:
                if a[0].lower() in w.window_text().lower():
                    w.set_focus()
                    r = w.rectangle()
                    _pa().click((r.left + r.right) // 2, (r.top + r.bottom) // 2)
                    return "🖱 Text-window click: " + w.window_text()[:50]
            except Exception as _e:
                continue
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        from brain.smart_automation import smart_click
        return str(smart_click(a[0]))
    except Exception as _e:
        return "❌ '" + a[0] + "' screen par nahi mila (UIA + vision try kiya)"


def click_color(a):
    rgb = tuple(int(x) for x in re.findall(r"\d+", a[0])[:3])
    tol = int(a[1]) if len(a) > 1 else 18
    scr = _shot_np().astype(int)
    d = np.abs(scr - np.array(rgb)).sum(axis=2)
    ys, xs = np.where(d < tol * 3)
    if len(xs) == 0:
        return "❌ Wo color screen par nahi"
    i = random.randrange(len(xs))
    _pa().click(int(xs[i]), int(ys[i]))
    return "🖱 Color" + str(rgb) + " click @ (" + str(xs[i]) + "," + str(ys[i]) + ")  [" + str(len(xs)) + " pixels]"


_AUTOCLK = {"on": False}


def auto_clicker(a):
    if a and a[0] == "stop":
        _AUTOCLK["on"] = False
        return "⏹ Auto clicker STOP"
    interval = float(a[0]) if a else 1.0
    count = int(a[1]) if len(a) > 1 else 50
    btn = a[2] if len(a) > 2 else "left"

    def _run():
        _AUTOCLK["on"] = True
        for i in range(count):
            if _stopped() or not _AUTOCLK["on"]:
                break
            _pa().click(button=btn)
            time.sleep(interval)
        _AUTOCLK["on"] = False
    return start_watch("auto_clicker", _run)


def click_loop(a):
    return auto_clicker(a)


def click_schedule(a):
    from brain.pc_automation import trig_once
    return trig_once([a[0] if a else "+5", "mouse click"])


def mouse_record(a):
    if a and a[0] == "stop":
        return stop_watch("mouse_rec")
    import ctypes
    u32 = ctypes.windll.user32
    pa = _pa()

    def _rec():
        rec = []
        last = time.time()
        while not _stopped() and not _flag("mouse_rec"):
            x, y = pa.position()
            l = u32.GetAsyncKeyState(0x01) & 1
            r = u32.GetAsyncKeyState(0x02) & 1
            if l or r:
                rec.append({"t": round(time.time() - last, 3), "x": x, "y": y,
                            "btn": "left" if l else "right"})
                last = time.time()
            time.sleep(0.04)
        (PCA / "mouse_rec.json").write_text(json.dumps(rec), encoding="utf-8")
    return start_watch("mouse_rec", _rec)


def mouse_replay(a):
    f = PCA / "mouse_rec.json"
    if not f.exists():
        return "❌ Pehle 'pc mouse record' se record karo"
    speed = float(a[0]) if a else 1.0
    ev = json.loads(f.read_text(encoding="utf-8"))
    for e in ev:
        if _stopped():
            break
        _pa().moveTo(e["x"], e["y"], duration=0.08)
        _pa().click(button=e["btn"])
        time.sleep(min(e["t"], 2) / speed)
    return "▶ Replay done (" + str(speed) + "x, " + str(len(ev)) + " clicks)"


def click_speed(a):
    try:
        from brain.computer_use import ComputerUse
        return str(ComputerUse().set_speed(a[0] if a else "normal"))
    except Exception as e:
        return "speed error: " + str(e)


def smooth_move(a):
    pts = [(int(a[i]), int(a[i + 1])) for i in range(0, len(a) - 1, 2)]
    for x, y in pts:
        _pa().moveTo(x, y, duration=random.uniform(0.3, 0.6), tween=_pa().easeOutQuad)
    return "🖱 Smooth move through " + str(len(pts)) + " points"


def random_click(a):
    cx, cy, r = int(a[0]), int(a[1]), int(a[2])
    n = int(a[3]) if len(a) > 3 else 10
    for _ in range(n):
        if _stopped():
            break
        _pa().moveTo(cx + random.randint(-r, r), cy + random.randint(-r, r),
                     duration=random.uniform(0.1, 0.35))
        _pa().click()
        time.sleep(random.uniform(0.3, 0.9))
    return "🖱 " + str(n) + " human-jaise random clicks (" + str(cx) + "," + str(cy) + ") r=" + str(r)


def click_monitor(a):
    mon, x, y = int(a[0]), int(a[1]), int(a[2])
    if mss:
        with mss.mss() as s:
            if mon < 1 or mon >= len(s.monitors):
                return "❌ Monitor " + str(mon) + " nahi (1.." + str(len(s.monitors) - 1) + ")"
            off = s.monitors[mon]
        _pa().moveTo(off["left"] + x, off["top"] + y, duration=0.3)
        _pa().click()
        return "🖱 Monitor " + str(mon) + " par click (" + str(x) + "," + str(y) + ")"
    return "❌ mss nahi"


def click_verify(a):
    _pa().click()
    time.sleep(1)
    return "✅ Click bheja + 1s wait (basic verify)"


def click_retry(a):
    for i in range(3):
        try:
            r = click_text(a)
            return "✅ Retry#" + str(i + 1) + " — " + r
        except Exception as _e:
            time.sleep(1)
    return "❌ 3 tries me fail"


# ==================================================== 3. KEYBOARD
def _expanders():
    f = PCA / "expanders.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def k_type(a):
    txt = "|".join(a)
    for ab, full in _expanders().items():
        txt = txt.replace(ab, full)
    _pa().write(txt, interval=0.02)
    return "⌨ Typed " + str(len(txt)) + " chars"


def k_typefile(a):
    txt = Path(_ex(a[0])).read_text(encoding="utf-8", errors="ignore")
    _pa().write(txt[:20000], interval=0.01)
    return "⌨ File content typed (" + str(len(txt)) + " chars)"


def k_press(a):
    _pa().press(a[0])
    return "⌨ Press: " + a[0]


def k_hotkey(a):
    keys = a[0].replace(" ", "").split("+")
    _pa().hotkey(*keys)
    return "⌨ Hotkey: " + "+".join(keys)


def k_keys(a):
    ks = "|".join(a).split(",")
    for k in ks:
        _pa().keyDown(k)
    time.sleep(0.05)
    for k in ks:
        _pa().keyUp(k)
    return "⌨ Combination: " + "+".join(ks)


def k_hold(a):
    _pa().keyDown(a[0])
    time.sleep(float(a[1]) if len(a) > 1 else 1)
    _pa().keyUp(a[0])
    return "⌨ Hold " + a[0]


def k_release(a):
    _pa().keyUp(a[0])
    return "⌨ Release " + a[0]


def k_repeat(a):
    key, n = a[0], int(a[1])
    gap = float(a[2]) if len(a) > 2 else 0.1
    for _ in range(n):
        if _stopped():
            break
        _pa().press(key)
        time.sleep(gap)
    return "⌨ " + key + " x" + str(n)


def k_macro(a):
    steps = a[0].split(">")
    for s in steps:
        if _stopped():
            break
        s = s.strip()
        try:
            if s.startswith("wait"):
                time.sleep(float(s[4:].strip() or 0.5))
            elif s.startswith("type"):
                _pa().write(s[4:], interval=0.02)
            elif s.startswith("press"):
                _pa().press(s[5:].strip())
            elif s.startswith("hotkey"):
                _pa().hotkey(*s[6:].split("+"))
            elif s.startswith("click"):
                _pa().click()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return "⌨ Macro chala (" + str(len(steps)) + " steps)"


def expander(a):
    f = PCA / "expanders.json"
    d = _expanders()
    if a and a[0] == "list":
        return "📖 Expanders:\n" + "\n".join(k + " → " + v[:50] for k, v in d.items()) or "(khali)"
    if a and a[0] == "del" and len(a) > 1:
        d.pop(a[1], None)
        f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        return "🗑 Expander delete"
    if a and len(a) >= 2:
        d[a[0]] = "|".join(a[1:])
        f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        return "✅ Expander '" + a[0] + "' save — 'pc type " + a[0] + "' par auto-expand"
    return "Usage: pc expander add|abbr|full-text  /  list  /  del|abbr"


def form_fill(a):
    win_q, fields = a[0], a[1:]
    try:
        from pywinauto import Desktop
        for w in Desktop(backend="uia").windows():
            try:
                if win_q.lower() not in w.window_text().lower():
                    continue
                w.set_focus()
                edits = w.descendants(control_type="Edit")
                for i, val in enumerate(fields):
                    if i >= len(edits):
                        break
                    edits[i].set_edit_text(val)
                return "✅ " + str(min(len(fields), len(edits))) + " fields fill: " + w.window_text()[:40]
            except Exception as _e:
                continue
    except Exception as e:
        return "❌ UIA form fill fail: " + str(e)
    return "❌ Window '" + win_q + "' nahi mili"


def login_type(a):
    site = a[0]
    c = _cred(site)
    if not c:
        return "❌ Vault me '" + site + "' nahi — pehle: pc cred add " + site + "|user|pass"
    _pa().write(c.get("user", ""), interval=0.03)
    _pa().press("tab")
    time.sleep(0.3)
    _pa().write(c.get("pass", ""), interval=0.03)
    _pa().press("enter")
    return "🔑 '" + site + "' login type (pass masked)"


def type_pass(a):
    c = _cred(a[0])
    if not c:
        return "❌ Vault me '" + a[0] + "' nahi"
    _pa().write(c.get("pass", ""), interval=0.03)
    return "🔑 Password typed (log me masked)"


def type_search(a):
    _pa().hotkey("ctrl", "l") if _fg_is_browser() else _pa().hotkey("ctrl", "f")
    time.sleep(0.4)
    _pa().write("|".join(a), interval=0.02)
    _pa().press("enter")
    return "⌨ Search type + enter"


def type_command(a):
    subprocess.Popen("cmd.exe", creationflags=0x00000008)
    time.sleep(1.2)
    _pa().write("|".join(a), interval=0.02)
    _pa().press("enter")
    return "⌨ CMD me command type"


def shortcut_add(a):
    import win32com.client
    dsk = Path.home() / "OneDrive" / "Desktop"
    lnk = win32com.client.Dispatch("WScript.Shell").CreateShortCut(str(dsk / (a[0] + ".lnk")))
    lnk.TargetPath = _ex(a[1])
    lnk.Save()
    return "✅ Desktop shortcut: " + a[0] + ".lnk"


_KEYREMAPS = {"capslock to ctrl": "00 00 1D 00 3A 00 00 00"}


def key_remap(a):
    _g("registry key remap (reboot chahiye)")
    m = " ".join(a).lower()
    if m not in _KEYREMAPS:
        return "❌ Sirf supported: " + ", ".join(_KEYREMAPS)
    import winreg
    with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Keyboard Layout") as k:
        winreg.SetValueEx(k, "Scancode Map", 0, winreg.REG_BINARY, bytes.fromhex(_KEYREMAPS[m]))
    return "✅ Remap set — reboot ke baad apply"


def _vkname(vk):
    import ctypes
    buf = ctypes.create_unicode_buffer(32)
    ctypes.windll.user32.GetKeyNameTextW(vk << 16, buf, 32)
    return (buf.value or ("vk" + str(vk))).lower().replace(" ", "")


def macro_record(a):
    if a and a[0] == "stop":
        return stop_watch("key_rec")
    import ctypes
    u32 = ctypes.windll.user32

    def _rec():
        events = []
        while not _stopped() and not _flag("key_rec"):
            for vk in list(range(0x08, 0x5B)) + list(range(0xBA, 0xC0)):
                if u32.GetAsyncKeyState(vk) & 1:
                    events.append({"t": now(), "key": _vkname(vk)})
                    time.sleep(0.02)
        (PCA / "key_rec.json").write_text(json.dumps(events), encoding="utf-8")
    return start_watch("key_rec", _rec)


def macro_replay(a):
    f = PCA / "key_rec.json"
    if not f.exists():
        return "❌ Pehle 'pc macro record' karo"
    ev = json.loads(f.read_text(encoding="utf-8"))
    for e in ev:
        if _stopped():
            break
        try:
            _pa().press(e["key"])
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        time.sleep(0.12)
    return "▶ Keyboard macro replay (" + str(len(ev)) + " keys)"


def typing_speed(a):
    try:
        from brain.computer_use import ComputerUse
        return str(ComputerUse().set_speed("type " + (a[0] if a else "normal")))
    except Exception as e:
        return "speed error: " + str(e)


def key_delay(a):
    return "⌨ Key delay " + a[0] + "s — type interval: 'pc type' har bar 0.02s (custom delay ke sath): pc macro type>" + a[0]


def type_special(a):
    txt = "|".join(a)
    if pyperclip:
        pyperclip.copy(txt)
        _pa().hotkey("ctrl", "v")
        return "⌨ Special chars pasted: " + txt[:40]
    _pa().write(txt, interval=0.02)
    return "⌨ Typed: " + txt[:40]


def type_unicode(a):
    return type_special(a)


def clip_paste_type(a):
    _pa().hotkey("ctrl", "v")
    return "⌨ Clipboard paste"


def secure_type(a):
    c = _cred(a[0]) if a else None
    if not c:
        return "❌ Vault entry nahi"
    _pa().write(c.get("pass", ""), interval=0.05)
    return "🔑 Secure masked typing (value log nahi hui)"


# ==================================================== 4. WINDOW
def win_open(a):
    subprocess.Popen("start \"\" " + _ex(a[0]), shell=True)
    time.sleep(1)
    return "🪟 Open: " + a[0]


def win_close(a):
    h, t = _find_win(a[0])
    win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
    return "🪟 Close: " + t[:50]


def win_min(a):
    h, t = _find_win(a[0])
    win32gui.ShowWindow(h, win32con.SW_MINIMIZE)
    return "🪟 Minimize: " + t[:50]


def win_max(a):
    h, t = _find_win(a[0])
    win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
    return "🪟 Maximize: " + t[:50]


def win_restore(a):
    h, t = _find_win(a[0])
    win32gui.ShowWindow(h, win32con.SW_RESTORE)
    return "🪟 Restore: " + t[:50]


def win_hide(a):
    h, t = _find_win(a[0])
    win32gui.ShowWindow(h, win32con.SW_HIDE)
    return "🪟 Hide: " + t[:50]


def win_show(a):
    for h, t in _wins():
        if a[0].lower() in t.lower():
            win32gui.ShowWindow(h, win32con.SW_SHOW)
            win32gui.SetForegroundWindow(h)
            return "🪟 Show: " + t[:50]
    return "❌ visible list me nahi mila"


def win_focus(a):
    h, t = _find_win(a[0])
    win32gui.ShowWindow(h, win32con.SW_RESTORE)
    win32gui.SetForegroundWindow(h)
    return "🪟 Focus: " + t[:50]


def win_front(a):
    return win_focus(a)


def win_back(a):
    h, t = _find_win(a[0])
    win32gui.SetWindowPos(h, win32con.HWND_BOTTOM, 0, 0, 0, 0,
                          win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
    return "🪟 Back: " + t[:50]


def win_move(a):
    h, t = _find_win(a[0])
    win32gui.MoveWindow(h, int(a[1]), int(a[2]), 800, 600, True)
    return "🪟 Move: " + t[:40] + " → (" + a[1] + "," + a[2] + ")"


def win_resize(a):
    h, t = _find_win(a[0])
    l, tp = win32gui.GetWindowRect(h)[:2]
    win32gui.MoveWindow(h, l, tp, int(a[1]), int(a[2]), True)
    return "🪟 Resize: " + t[:40] + " → " + a[1] + "x" + a[2]


def win_place(a):
    h, t = _find_win(a[0])
    win32gui.MoveWindow(h, int(a[1]), int(a[2]), int(a[3]), int(a[4]), True)
    return "🪟 Place: " + t[:40] + " @ (" + a[1] + "," + a[2] + ") " + a[3] + "x" + a[4]


def split_screen(a):
    ws = _wins()[:2]
    if len(ws) < 2:
        return "❌ 2 windows chahiye"
    w = win32api.GetSystemMetrics(0)
    h = win32api.GetSystemMetrics(1)
    win32gui.MoveWindow(ws[0][0], 0, 0, w // 2, h, True)
    win32gui.MoveWindow(ws[1][0], w // 2, 0, w // 2, h, True)
    return "🪟 Split: '" + ws[0][1][:25] + "' | '" + ws[1][1][:25] + "'"


def snap_win(a):
    h, t = _find_win(a[0])
    side = a[1] if len(a) > 1 else "left"
    w = win32api.GetSystemMetrics(0)
    hgt = win32api.GetSystemMetrics(1)
    r = {"left": (0, 0, w // 2, hgt), "right": (w // 2, 0, w // 2, hgt),
         "top": (0, 0, w, hgt // 2), "max": (0, 0, w, hgt)}.get(side)
    if not r:
        return "❌ side: left/right/top/max"
    win32gui.ShowWindow(h, win32con.SW_RESTORE)
    win32gui.MoveWindow(h, *r, True)
    return "🪟 Snap " + side + ": " + t[:40]


def win_list(a):
    ws = _wins()
    return "🪟 " + str(len(ws)) + " windows:\n" + "\n".join("  " + t[:70] for h, t in ws[:30])


def win_find_title(a):
    r = [(h, t) for h, t in _wins() if a[0].lower() in t.lower()]
    return "🔎 " + str(len(r)) + ":\n" + "\n".join(t[:70] for h, t in r[:10])


def win_find_proc(a):
    out = []
    for h, t in _wins():
        try:
            _, pid = win32gui.GetWindowThreadProcessId(h)
            out.append((psutil.Process(pid).name() if psutil else "?") + "  " + t[:60])
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    hits = [o for o in out if a[0].lower() in o.lower()]
    return "\n".join(hits[:20]) or "❌ nahi mila"


def close_all_wins(a):
    _g("close ALL windows")
    n = 0
    for h, t in _wins():
        if any(k in t.lower() for k in ("oktimas", "dashboard", "program manager", "settings")):
            continue
        try:
            win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
            n += 1
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return "🪟 " + str(n) + " windows ko close bheja"


def min_all(a):
    _ps("(New-Object -ComObject Shell.Application).MinimizeAll()")
    return "🪟 Sab minimize"


def win_top(a):
    h, t = _find_win(a[0])
    on = (a[1] != "off") if len(a) > 1 else True
    win32gui.SetWindowPos(h, win32con.HWND_TOPMOST if on else win32con.HWND_NOTOPMOST,
                          0, 0, 0, 0, win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
    return "🪟 Always-on-top " + ("ON: " if on else "OFF: ") + t[:40]


def win_alpha(a):
    h, t = _find_win(a[0])
    pct = int(a[1]) if len(a) > 1 else 70
    st = win32api.GetWindowLong(h, win32con.GWL_EXSTYLE)
    win32api.SetWindowLong(h, win32con.GWL_EXSTYLE, st | win32con.WS_EX_LAYERED)
    win32gui.SetLayeredWindowAttributes(h, 0, int(255 * pct / 100), win32con.LWA_ALPHA)
    return "🪟 Transparency " + str(pct) + "%: " + t[:40]


def win_shot(a):
    h, t = _find_win(a[0])
    l, tp, r, b = win32gui.GetWindowRect(h)
    out = str(PCA / "tmp" / ("win_" + str(int(time.time())) + ".png"))
    ImageGrab.grab(bbox=(l, tp, r, b)).save(out)
    return "📸 Window shot: " + out


def win_title(a):
    h, _t = _find_win(a[0])
    win32gui.SetWindowText(h, a[1])
    return "🪟 Title → '" + a[1] + "'"


def tile_wins(a):
    fg = win32gui.GetForegroundWindow()
    ws = [w for w in _wins() if w[0] != fg][:6]
    n = len(ws)
    if not n:
        return "❌ Windows nahi"
    w = win32api.GetSystemMetrics(0)
    hgt = win32api.GetSystemMetrics(1)
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    for i, (h, t) in enumerate(ws):
        cx, cy = i % cols, i // cols
        win32gui.ShowWindow(h, win32con.SW_RESTORE)
        win32gui.MoveWindow(h, cx * w // cols, cy * hgt // rows, w // cols, hgt // rows, True)
    return "🪟 " + str(n) + " windows tile/grid"


# ==================================================== 5. APP & PROGRAM
def app_open(a):
    subprocess.Popen("start \"\" \"" + a[0] + "\"", shell=True)
    time.sleep(0.8)
    return "🚀 Open: " + a[0]


def app_close(a):
    p = _pfind(a[0])
    if not p:
        return "❌ '" + a[0] + "' chal nahi raha"
    _g("app close: " + a[0])
    p.terminate()
    return "🛑 Close: " + (p.info["name"] or a[0])


def app_restart(a):
    _g("app restart: " + a[0])
    p = _pfind(a[0])
    exe = a[1] if len(a) > 1 else None
    if p and not exe:
        try:
            exe = p.exe()
        except Exception as _e:
            exe = None
    if p:
        p.terminate()
        time.sleep(1.5)
    if exe:
        subprocess.Popen([exe])
        return "🔄 Restart: " + a[0]
    return "❌ exe path nahi mila — doosra arg path do"


def app_install(a):
    _g("app install: " + a[0])
    r = _sh(["winget", "install", "--id", a[0], "--accept-source-agreements",
             "--accept-package-agreements", "-e"], timeout=300)
    return "📦 Install:\n" + r[:800]


def app_uninstall(a):
    _g("app UNINSTALL: " + a[0])
    r = _sh(["winget", "uninstall", a[0]], timeout=300)
    return "📦 Uninstall:\n" + r[:800]


def app_update(a):
    args = ["winget", "upgrade", "--id", a[0], "--accept-source-agreements", "-e"] if a else ["winget", "upgrade"]
    r = _sh(args, timeout=300)
    return "⬆ Update:\n" + r[:1200]


def apps_open(a):
    for x in a:
        subprocess.Popen("start \"\" \"" + x + "\"", shell=True)
        time.sleep(0.4)
    return "🚀 " + str(len(a)) + " apps open"


def startup(a):
    import winreg
    out = []
    for root, path in [(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
                       (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run")]:
        try:
            with winreg.OpenKey(root, path) as k:
                i = 0
                while i < 40:
                    try:
                        n, v, _t = winreg.EnumValue(k, i)
                        out.append(n.ljust(28) + " " + v[:55])
                        i += 1
                    except OSError:
                        break
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return "🏁 Startup apps:\n" + "\n".join(out[:25])


def startup_add(a):
    _g("startup add: " + a[0])
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run",
                        0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, a[0], 0, winreg.REG_SZ, a[1])
    return "✅ Startup add: " + a[0]


def startup_remove(a):
    _g("startup remove: " + a[0])
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run",
                            0, winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k, a[0])
        return "🗑 Startup remove: " + a[0]
    except FileNotFoundError:
        return "❌ Startup me nahi"


def priority(a):
    pname = a[0]
    lvl = (a[1] if len(a) > 1 else "high").upper()
    p = _pfind(pname)
    if not p:
        return "❌ process nahi"
    p.nice(getattr(psutil, "PRIORITY_" + lvl))
    return "⚡ " + (p.info["name"] or pname) + " priority = " + lvl


def permissions(a):
    subprocess.Popen("start ms-settings:appsfeatures", shell=True)
    return "🔓 Windows app-permissions settings khul gaya"


def crash_watch(a):
    if a and a[0] == "stop":
        return stop_watch("crash_watch")
    names = [x.lower() for x in a] or ["chrome"]

    def _w():
        seen = {n: (_pfind(n) is not None) for n in names}
        while not _stopped() and not _flag("crash_watch"):
            time.sleep(5)
            for n in names:
                here = _pfind(n) is not None
                if seen[n] and not here:
                    notify("OKTIMAS Crash Monitor", "💥 CRASH: " + n + " band ho gaya!")
                    _audit("crash", n, ok=False)
                seen[n] = here
    return start_watch("crash_watch", _w)


def auto_restart_app(a):
    name, cmd = a[0], (a[1] if len(a) > 1 else a[0])

    def _w():
        while not _stopped() and not _flag("auto_restart"):
            time.sleep(8)
            if not _pfind(name):
                try:
                    subprocess.Popen(cmd, shell=True)
                    notify("OKTIMAS Auto-Restart", name + " dobara chala diya")
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
    return start_watch("auto_restart", _w)


def usage(a):
    if a and a[0] == "stop":
        return stop_watch("usage")
    if a and a[0] == "report":
        try:
            d = json.loads(USAGE_F.read_text(encoding="utf-8"))
        except Exception as _e:
            d = {}
        top = sorted(d.items(), key=lambda kv: -kv[1])[:15]
        return "📊 App usage:\n" + "\n".join(str(int(s // 60)) + "m " + str(int(s % 60)).zfill(2) + "s  " + k for k, s in top) or "(khali — 'pc usage' se start karo)"

    def _w():
        d = {}
        while not _stopped() and not _flag("usage"):
            time.sleep(5)
            try:
                fg = win32gui.GetForegroundWindow()
                _, pid = win32gui.GetWindowThreadProcessId(fg)
                nm = psutil.Process(pid).name()
                d[nm] = d.get(nm, 0) + 5
                USAGE_F.write_text(json.dumps(d), encoding="utf-8")
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("usage", _w)


def app_block(a):
    if a and a[0] == "stop":
        return stop_watch("app_block")
    bl = [x for x in a if x != "start"]
    _g("app blocker ON: " + ",".join(bl))

    def _w():
        while not _stopped() and not _flag("app_block"):
            time.sleep(3)
            for n in bl:
                p = _pfind(n)
                if p:
                    try:
                        p.kill()
                        notify("OKTIMAS App Blocker", n + " blocked (kill)")
                    except Exception as _e:
                        _sf_log(__file__, 0, _e)
    return start_watch("app_block", _w)


_LIMITS = {}


def time_limit(a):
    name, mins = a[0], int(a[1])
    _g("time limit " + name + " " + str(mins) + "m")
    _LIMITS[name] = mins

    def _w():
        used = 0
        while not _stopped() and not _flag("time_limit_" + name):
            time.sleep(60)
            used += 1
            if used >= mins:
                p = _pfind(name)
                if p:
                    try:
                        p.kill()
                    except Exception as _e:
                        _sf_log(__file__, 0, _e)
                    notify("OKTIMAS Time Limit", name + " ki " + str(mins) + "m limit khatam — band")
                break
    return start_watch("time_limit_" + name, _w)


def app_schedule(a):
    from brain.pc_automation import trig_daily
    return trig_daily([a[0], "|".join(a[1:])])


def run_exe(a):
    subprocess.Popen([_ex(a[0])] + a[1:])
    return "🚀 EXE: " + a[0]


def run_bat(a):
    r = _sh(["cmd", "/c", _ex(a[0])], timeout=120)
    return "🦇 BAT:\n" + r[:1500]


def run_ps(a):
    r = _ps("|".join(a), timeout=120)
    return "⚡ PS:\n" + r[:1500]


_DANGER_CMD = re.compile(r"(format|del\s+/[sf]|rmdir\s+/s|diskpart|cipher\s+/w|rd\s+/s|reg\s+delete|bcdedit)", re.I)


def run_cmd(a):
    c = "|".join(a)
    if _DANGER_CMD.search(c):
        _g("danger cmd: " + c[:60])
    return "🖥 CMD:\n" + _sh(c, timeout=120)[:1500]


def run_py(a):
    r = _sh([sys.executable, "-X", "utf8", _ex(a[0])] + a[1:], timeout=300)
    return "🐍 PY:\n" + r[:2000]


def run_js(a):
    r = _sh([r"C:\Program Files\nodejs\node.EXE", _ex(a[0])] + a[1:], timeout=300)
    return "🟨 JS:\n" + r[:2000]


def run_admin(a):
    import ctypes
    r = ctypes.windll.shell32.ShellExecuteW(None, "runas", _ex(a[0]), " ".join(a[1:]), None, 1)
    return "🛡 Admin launch (UAC prompt) rc=" + str(r)


def activity(a):
    try:
        lines = AUDIT_F.read_text(encoding="utf-8").strip().splitlines()[-(int(a[0]) if a else 15):]
        return "📜 Activity:\n" + "\n".join(l[:140] for l in lines)
    except Exception as _e:
        return "(activity log khali)"


# ==================================================== 6. SYSTEM
def sys_shutdown(a):
    if a and a[0] == "cancel":
        return _sh("shutdown /a").replace("OK (no output)", "✅ Shutdown cancel")
    _g("SHUTDOWN (60s)")
    _sh("shutdown /s /t 60")
    return "⛔ 60 sec me shutdown (cancel: pc shutdown cancel)"


def sys_restart(a):
    _g("PC RESTART (60s)")
    _sh("shutdown /r /t 60")
    return "🔄 60 sec me restart"


def sys_sleep(a):
    _sh("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
    return "😴 Sleep"


def sys_hibernate(a):
    _sh("rundll32.exe powrprof.dll,SetSuspendState 1,1,0")
    return "🐻 Hibernate"


def sys_lock(a):
    _sh("rundll32.exe user32.dll,LockWorkStation")
    return "🔒 PC lock"


def sys_logoff(a):
    _g("logoff")
    _sh("shutdown /l")
    return "👋 Logoff"


def switch_user(a):
    sys_lock([])
    return "👤 Lock screen (Switch User wahan se)"


def screen_off(a):
    import ctypes
    ctypes.windll.user32.PostMessageW(0xFFFF, 0x0112, 0xF170, 2)
    return "🖤 Screen off"


def brightness(a):
    if a and a[0] == "get":
        v = _ps("(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness")
        return "🔆 Brightness: " + v + "%"
    lvl = int(a[0])
    _ps("(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1," + str(lvl) + ")")
    return "🔆 Brightness = " + str(lvl) + "%"


def volume(a):
    n = int(re.sub(r"[^\d-]", "", a[0]) or 4)
    for _ in range(min(abs(n), 30)):
        _pa().press("volumeup" if n > 0 else "volumedown")
    return "🔊 Volume " + ("+" if n > 0 else "-") + str(abs(n)) + " steps"


def mute(a):
    _pa().press("volumemute")
    return "🔇 Mute toggle"


def wifi(a):
    _g("wifi " + a[0])
    st = "enabled" if a[0] in ("on", "enable") else "disabled"
    r = _sh("netsh interface set interface \"Wi-Fi\" " + st)
    return "📶 Wi-Fi " + st + ": " + r[:200]


def bluetooth(a):
    subprocess.Popen("start ms-settings:bluetooth", shell=True)
    return "🔵 Bluetooth settings (toggle admin maangta hai — wahan se)"


def airplane(a):
    subprocess.Popen("start ms-settings:network-airplanemode", shell=True)
    return "✈ Airplane mode settings"


def battery(a):
    b = psutil.sensors_battery() if psutil else None
    if not b:
        return "🔋 Battery nahi (desktop?)"
    return "🔋 " + str(round(b.percent)) + "% — " + ("⚡ charging" if b.power_plugged else "🔌 on battery")


def cpu(a):
    per = psutil.cpu_percent(interval=0.6, percpu=True)
    return "🧠 CPU " + str(round(sum(per) / len(per))) + "%  freq " + str(round(psutil.cpu_freq().current)) + "MHz"


def ram(a):
    m = psutil.virtual_memory()
    return "💾 RAM " + str(m.percent) + "%  (" + str(m.used // 1048576) + "MB / " + str(m.total // 1048576) + "MB)"


def disk(a):
    out = []
    for d in psutil.disk_partitions():
        try:
            u = psutil.disk_usage(d.mountpoint)
            out.append(d.device + " " + str(u.percent) + "% used — " + str(u.free // 1073741824) + "GB free")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return "💽 Disk:\n" + "\n".join(out)


def temp(a):
    v = _ps("(Get-WmiObject MSAcpi_ThermalZoneTemperature -ErrorAction SilentlyContinue | Select -First 1).CurrentTemperature")
    try:
        return "🌡 CPU zone: " + str(round(int(v) / 10 - 273.15, 1)) + "°C"
    except Exception as _e:
        return "🌡 Temp nahi mila (thermal zone admin maangta hai)"


def kill_proc(a):
    _g("kill process: " + a[0])
    p = _pfind(a[0])
    if not p:
        return "❌ nahi mila"
    p.kill()
    return "💀 Killed " + str(p.info["name"])


def registry_get(a):
    import winreg
    path = a[0]
    val = a[1] if len(a) > 1 else None
    hive = winreg.HKEY_LOCAL_MACHINE if path.upper().startswith("HKLM") else winreg.HKEY_CURRENT_USER
    p = path.split("\\", 1)[1]
    with winreg.OpenKey(hive, p) as k:
        if val:
            v, t = winreg.QueryValueEx(k, val)
            return "🗂 " + path + "\\" + val + " = " + str(v)
        i, out = 0, []
        while i < 30:
            try:
                n, v, _t = winreg.EnumValue(k, i)
                out.append(n + " = " + str(v)[:50])
                i += 1
            except OSError:
                break
        return "🗂 " + "\n".join(out)


def registry_set(a):
    _g("registry SET " + a[0] + "\\" + a[1] + "=" + a[2])
    import winreg
    path, val, data = a[0], a[1], "|".join(a[2:])
    hive = winreg.HKEY_LOCAL_MACHINE if path.upper().startswith("HKLM") else winreg.HKEY_CURRENT_USER
    p = path.split("\\", 1)[1]
    with winreg.CreateKey(hive, p) as k:
        winreg.SetValueEx(k, val, 0, winreg.REG_SZ, data)
    return "✅ Registry set"


def restore_point(a):
    _g("system restore point banana")
    r = _ps("Checkpoint-Computer -Description 'OKTIMAS' -RestorePointType MODIFY_SETTINGS", timeout=180)
    return "🛟 Restore point: " + (r[:300] or "ban gaya (ya policy block — 'pc restore point' dobara dekho)")


def drivers(a):
    r = _ps("Get-PnpDevice | Where-Object {$_.Status -ne 'OK'} | Select -First 12 FriendlyName,Status | Format-Table -AutoSize")
    return "🧩 Drivers (problems):\n" + (r[:1200] or "Sab OK ✅")


def health(a):
    parts = [battery([]), cpu([]), ram([]), disk([]), temp([]),
             "⏱ Uptime: " + str(timedelta(seconds=int(time.time() - psutil.boot_time())))]
    return "🩺 OKTIMAS PC HEALTH REPORT\n" + "\n".join(parts)


# ==================================================== 7. CLIPBOARD
def _clip_push(txt):
    try:
        h = json.loads(CLIP_HIST_F.read_text(encoding="utf-8")) if CLIP_HIST_F.exists() else []
    except Exception as _e:
        h = []
    if txt and (not h or h[-1] != txt):
        h.append(txt)
        with LOCKS:
            CLIP_HIST_F.write_text(json.dumps(h[-200:], ensure_ascii=False), encoding="utf-8")


def clip_copy(a):
    txt = "|".join(a)
    pyperclip.copy(txt)
    _clip_push(txt)
    return "📋 Copied: " + txt[:60]


def clip_cut(a):
    _pa().hotkey("ctrl", "x")
    return "✂ Cut (selection)"


def clip_paste(a):
    try:
        _clip_push(pyperclip.paste())
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    _pa().hotkey("ctrl", "v")
    return "📋 Pasted"


def clip_history(a):
    h = json.loads(CLIP_HIST_F.read_text(encoding="utf-8")) if CLIP_HIST_F.exists() else []
    n = int(a[0]) if a else 15
    return "🕘 Clip history (last " + str(n) + "):\n" + "\n".join(
        str(i + 1) + ". " + x[:70] for i, x in enumerate(h[-n:][::-1]))


def clip_search(a):
    h = json.loads(CLIP_HIST_F.read_text(encoding="utf-8")) if CLIP_HIST_F.exists() else []
    r = [x for x in h if a[0].lower() in x.lower()]
    return "🔎 " + str(len(r)) + " clips:\n" + "\n".join(x[:80] for x in r[-10:])


def clip_clear(a):
    pyperclip.copy("")
    CLIP_HIST_F.write_text("[]", encoding="utf-8")
    return "🧹 Clipboard + history clear"


def clip_transform(a):
    op = a[0]
    x = pyperclip.paste()
    ops = {"strip": x.strip, "upper": x.upper, "lower": x.lower, "title": x.title,
           "reverse": lambda: x[::-1],
           "base64": lambda: base64.b64encode(x.encode()).decode(),
           "unbase64": lambda: base64.b64decode(x).decode(errors="replace"),
           "md5": lambda: hashlib.md5(x.encode()).hexdigest(),
           "urdu": lambda: x.replace("؟", "?").replace("،", ",")}
    if op not in ops:
        return "❌ Ops: " + ", ".join(ops)
    pyperclip.copy(ops[op]())
    return "🪄 Transform '" + op + "' → " + pyperclip.paste()[:60]


def clip_case(a):
    return clip_transform([a[0] if a and a[0] in ("upper", "lower", "title") else "upper"])


def clip_spaces(a):
    x = re.sub(r"[ \t]+", " ", pyperclip.paste())
    pyperclip.copy(x)
    return "🧹 Extra spaces removed"


def clip_lines(a):
    x = re.sub(r"\n{2,}", "\n", pyperclip.paste())
    pyperclip.copy(x)
    return "🧹 Extra line breaks removed"


def clip_replace(a):
    x = pyperclip.paste().replace(a[0], a[1] if len(a) > 1 else "")
    pyperclip.copy(x)
    return "🔁 Replace → " + x[:60]


def clip_tofile(a):
    p = _ex(a[0] if a else str(PCA / "tmp" / "clip.txt"))
    Path(p).write_text(pyperclip.paste(), encoding="utf-8")
    return "📋→📄 " + p


def file_toclip(a):
    txt = Path(_ex(a[0])).read_text(encoding="utf-8", errors="ignore")[:500000]
    pyperclip.copy(txt)
    return "📄→📋 " + str(len(txt)) + " chars copied"


def clip_imgcopy(a):
    im = ImageGrab.grabclipboard()
    if not im:
        return "❌ Clipboard me image nahi"
    if isinstance(im, list):
        return "🖼 Clipboard files: " + "; ".join(im[:3])
    p = str(PCA / "tmp" / ("clip_" + str(int(time.time())) + ".png"))
    im.convert("RGB").save(p)
    return "🖼 Clipboard image saved: " + p


def clip_imgpaste(a):
    bmp = io.BytesIO()
    _getimg(a[0]).convert("RGB").save(bmp, "BMP")
    data = bmp.getvalue()[14:]
    win32clipboard = __import__("win32clipboard")
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
    win32clipboard.CloseClipboard()
    _pa().hotkey("ctrl", "v")
    return "🖼 Image paste: " + a[0]


def clip_watch(a):
    if a and a[0] == "stop":
        return stop_watch("clip_watch")

    def _w():
        last = None
        while not _stopped() and not _flag("clip_watch"):
            time.sleep(1)
            try:
                t = pyperclip.paste()
                if t and t != last:
                    last = t
                    _clip_push(t)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("clip_watch", _w)


_CLIP_RULES = []


def clip_trigger(a):
    if a and a[0] == "list":
        return "⚡ Clip rules:\n" + "\n".join("'" + r[0] + "' → " + r[1] for r in _CLIP_RULES) or "(koi rule nahi)"
    if a and a[0] == "stop":
        return stop_watch("clip_trig")
    _CLIP_RULES.append((a[0], "|".join(a[1:])))

    def _w():
        while not _stopped() and not _flag("clip_trig"):
            time.sleep(1)
            try:
                t = pyperclip.paste() or ""
                for pat, cmd in list(_CLIP_RULES):
                    if re.search(pat, t):
                        _audit("clip_trigger", pat + " → " + cmd)
                        from brain.pc_automation import pc_automation_command
                        pc_automation_command("pc " + cmd)
                        _CLIP_RULES.remove((pat, cmd))
                        return
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("clip_trig", _w)


def clip_slot(a):
    i, act = int(a[0]), (a[1] if len(a) > 1 else "save")
    f = PCA / "slots.json"
    slots = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if act == "save":
        slots[str(i)] = pyperclip.paste()
    else:
        pyperclip.copy(slots.get(str(i), ""))
    f.write_text(json.dumps(slots, ensure_ascii=False), encoding="utf-8")
    return "🗃 Slot " + str(i) + " " + act + ": " + slots.get(str(i), "")[:50]


def clip_encrypt(a):
    x = pyperclip.paste().encode()
    pyperclip.copy(_FERNET.encrypt(x).decode() if _FERNET else "FAIL")
    return "🔐 Clipboard encrypted"


def clip_decrypt(a):
    x = pyperclip.paste().encode()
    pyperclip.copy(_FERNET.decrypt(x).decode() if _FERNET else "FAIL")
    return "🔓 Clipboard decrypted"


def clip_schedule(a):
    delay, txt = float(a[0]), "|".join(a[1:])

    def _later():
        time.sleep(delay)
        if not _stopped():
            pyperclip.copy(txt)
            _pa().hotkey("ctrl", "v")
    threading.Thread(target=_later, daemon=True).start()
    return "⏰ " + str(delay) + "s baad paste hoga"


# ==================================================== 8. SCREEN & DISPLAY
def shot_full(a):
    out = _ex(a[0] if a else str(PCA / "tmp" / ("shot_" + str(int(time.time())) + ".png")))
    ImageGrab.grab().save(out)
    return "📸 " + out


def shot_area(a):
    l, t, r, b = map(int, a[:4])
    out = _ex(a[4] if len(a) > 4 else str(PCA / "tmp" / ("area_" + str(int(time.time())) + ".png")))
    ImageGrab.grab(bbox=(l, t, r, b)).save(out)
    return "📸 Area: " + out


def shot_scroll(a):
    out = _ex(a[0] if a else str(PCA / "tmp" / ("scroll_" + str(int(time.time())) + ".png")))
    n = int(a[1]) if len(a) > 1 else 4
    frames = []
    for i in range(n):
        frames.append(np.array(ImageGrab.grab().convert("RGB")))
        _pa().press("pagedown")
        time.sleep(0.8)
    h = min(f.shape[0] for f in frames)
    w = min(f.shape[1] for f in frames)
    total = h + sum(h - 60 for _ in frames[1:])
    canvas = np.zeros((total, w, 3), dtype=np.uint8)
    canvas[0:h] = frames[0][:h, :w]
    y = h
    for f in frames[1:]:
        seg = min(h, len(canvas) - y)
        if seg <= 0:
            break
        canvas[y:y + seg] = f[:seg, :w]
        y += h - 60
    Image.fromarray(canvas[:y]).save(out)
    return "📸 Scrolling shot (" + str(n) + " frames stitched): " + out


def shot_schedule(a):
    if a and a[0] == "stop":
        return stop_watch("shot_sched")
    gap = float(a[0]) if a else 300

    def _w():
        while not _stopped() and not _flag("shot_sched"):
            time.sleep(gap)
            shot_full([])
    return start_watch("shot_sched", _w)


_REC = {"on": False}


def rec_screen(a):
    if a and a[0] == "stop":
        _REC["on"] = False
        return "⏹ Rec stop — file save ho gayi"
    fps = int(a[0]) if a else 8
    secs = float(a[1]) if len(a) > 1 else 30
    area = tuple(map(int, a[2:6])) if len(a) > 5 else None
    out = str(PCA / "tmp" / ("rec_" + str(int(time.time())) + ".avi"))

    def _rec():
        with mss.mss() as s:
            mon = s.monitors[1]
            box = {"left": area[0], "top": area[1], "width": area[2] - area[0],
                   "height": area[3] - area[1]} if area else dict(mon)
            w = box["width"] - box["width"] % 2
            h = box["height"] - box["height"] % 2
            box["width"], box["height"] = w, h
            vw = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*"XVID"), fps, (w, h))
            _REC["on"] = True
            t0 = time.time()
            while _REC["on"] and time.time() - t0 < secs and not _stopped():
                vw.write(cv2.cvtColor(np.array(s.grab(box))[:, :, :3], cv2.COLOR_RGB2BGR))
                time.sleep(1.0 / fps)
            vw.release()
            _REC["on"] = False
            notify("OKTIMAS Recorder", "Video save: " + out)
    return start_watch("rec_screen", _rec)


def rec_area(a):
    return rec_screen(a)


def color_at(a):
    x, y = int(a[0]), int(a[1])
    px = np.array(ImageGrab.grab(bbox=(x, y, x + 1, y + 1)).convert("RGB"))[0, 0]
    return "🎨 (" + str(x) + "," + str(y) + ") = RGB" + str(tuple(int(v) for v in px)) + \
        "  #" + format(px[0], "02X") + format(px[1], "02X") + format(px[2], "02X")


def pixel_at(a):
    return color_at(a)


def find_image(a):
    tmpl = np.array(_getimg(a[0]).convert("RGB"))
    res = cv2.matchTemplate(_shot_np(), tmpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    return ("✅ Image @ " + str(loc) + " (" + format(mx, ".0%") + ")") if mx > 0.72 \
        else ("❌ nahi mila (" + format(mx, ".0%") + ")")


def find_text(a):
    txt = _fg_text()
    hits = [l.strip() for l in txt.splitlines() if a[0].lower() in l.lower()]
    return "🔎 " + str(len(hits)) + " lines me '" + a[0] + "':\n" + "\n".join(hits[:10]) or \
        "❌ foreground UIA text me nahi mila"


def ocr_screen(a):
    p = str(PCA / "tmp" / ("ocr_" + str(int(time.time())) + ".png"))
    shot_full([p])
    try:
        from tools.ocr_engine import ocr
        return str(ocr(p))
    except Exception as e:
        return "OCR error: " + str(e)


def change_watch(a):
    if a and a[0] == "stop":
        return stop_watch("change_watch")

    def _w():
        last = None
        while not _stopped() and not _flag("change_watch"):
            time.sleep(2)
            try:
                im = ImageGrab.grab().convert("L").resize((64, 48))
                h = hashlib.md5(im.tobytes()).hexdigest()
                if last and h != last:
                    notify("OKTIMAS Screen", "Screen change detect!")
                    _audit("screen_change")
                last = h
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("change_watch", _w)


_POPUPW = ("popup", "alert", "error", "warning", "javascript:", "confirm")


def popup_watch(a):
    if a and a[0] == "stop":
        return stop_watch("popup_watch")

    def _w():
        while not _stopped() and not _flag("popup_watch"):
            time.sleep(2)
            try:
                for h, t in _wins():
                    cls = win32gui.GetClassName(h)
                    tl = t.lower()
                    if (cls == "#32770" or any(k in tl for k in _POPUPW)) and t and "oktimas" not in tl:
                        win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
                        _audit("popup_closed", t[:80])
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("popup_watch", _w)


def error_watch(a):
    if a and a[0] == "stop":
        return stop_watch("error_watch")
    last_hit = [0.0]

    def _w():
        while not _stopped() and not _flag("error_watch"):
            time.sleep(4)
            try:
                t = _fg_text().lower()
                if any(k in t for k in ("error", "exception", "failed", "crash")) and time.time() - last_hit[0] > 60:
                    last_hit[0] = time.time()
                    notify("OKTIMAS Error Watch", "Screen par error dikh raha hai!")
                    _audit("error_seen", t[:120], ok=False)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("error_watch", _w)


def bright_schedule(a):
    f = PCA / "bright_sched.json"
    rules = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    rules.append({"time": a[0], "level": int(a[1])})
    f.write_text(json.dumps(rules), encoding="utf-8")

    def _w():
        done = set()
        while not _stopped() and not _flag("bright_sched"):
            hm = datetime.now().strftime("%H:%M")
            for r in rules:
                if r["time"] == hm and hm not in done:
                    brightness([str(r["level"])])
                    done.add(hm)
            time.sleep(20)
    return start_watch("bright_sched", _w)


def night_mode(a):
    import ctypes
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    hdc = user32.GetDC(0)
    on = not (a and a[0] == "off")
    ramp = (ctypes.c_ushort * 768)()
    warm = (1.0, 0.85, 0.68) if on else (1.0, 1.0, 1.0)
    for i in range(256):
        for ci, m in enumerate(warm):
            ramp[ci * 256 + i] = min(65535, int(m * i / 255 * 65535))
    gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(ramp))
    user32.ReleaseDC(0, hdc)
    return "🌙 Night mode " + ("ON (warm gamma)" if on else "OFF")


def display_switch(a):
    os.system("start \"\" C:\\Windows\\System32\\DisplaySwitch.exe")
    return "🖥 DisplaySwitch project menu"


def monitors(a):
    if mss:
        with mss.mss() as s:
            return "🖥 Monitors:\n" + "\n".join(
                "  #" + str(i) + ": " + str(m["width"]) + "x" + str(m["height"]) +
                " @ (" + str(m["left"]) + "," + str(m["top"]) + ")" for i, m in enumerate(s.monitors))
    return "❌ mss nahi"


def lock_schedule(a):
    from brain.pc_automation import trig_daily
    return trig_daily([a[0], "sys lock"])


# ==================================================== 9. BROWSER
def _safe_url(u):
    """URL se command-injection characters hatao (security)."""
    import re as _re
    u = str(u or "about:blank").strip()
    u = _re.sub(r"[^A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%\-]", "", u)
    if any(c in u for c in ('"', '`', '$', '&', '|', ';', '\\n', '\\r')) or u.startswith("-"):
        return "about:blank"
    return u


def web_open(a):
    url = a[0] if a[0].startswith("http") else "https://" + a[0]
    url = _safe_url(url)
    subprocess.Popen(["start", "", CHROME, "--new-window", url], shell=True)
    return "🌐 " + url


def tab_new(a):
    url = _safe_url(a[0] if a else "about:blank")
    subprocess.Popen(["start", "", CHROME, url], shell=True)
    return "🗂 New tab"


def tab_close(a):
    _pa().hotkey("ctrl", "w")
    return "🗂 Tab close"


def tab_next(a):
    _pa().hotkey("ctrl", "tab")
    return "🗂 Next tab"


def page_refresh(a):
    _pa().hotkey("f5")
    return "🔄 Refresh"


def page_back(a):
    _pa().hotkey("alt", "left")
    return "⬅ Back"


def page_forward(a):
    _pa().hotkey("alt", "right")
    return "➡ Forward"


def _get(url, timeout=15):
    req = urllib.request.Request(url if url.startswith("http") else "https://" + url,
                                 headers={"User-Agent": "Mozilla/5.0 OKTIMAS"})
    return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", errors="replace")


def click_link(a):
    _pa().hotkey("ctrl", "f")
    time.sleep(0.5)
    _pa().write(a[0], interval=0.02)
    time.sleep(0.6)
    _pa().press("esc")
    _pa().press("enter")
    return "🔗 Link find+enter: " + a[0]


def click_button(a):
    return click_text(a)


def form_fill_web(a):
    win_q, fields = a[0], a[1:]
    try:
        from pywinauto import Desktop
        for w in Desktop(backend="uia").windows():
            try:
                if win_q.lower() not in w.window_text().lower():
                    continue
                w.set_focus()
                edits = w.descendants(control_type="Edit")
                for i, v in enumerate(fields[:len(edits)]):
                    edits[i].set_edit_text(v)
                return "✅ Web form fill (" + str(min(len(fields), len(edits))) + " fields)"
            except Exception as _e:
                continue
    except Exception as e:
        return "❌ " + str(e)
    return "❌ browser window nahi mili"


def login_web(a):
    site = a[0]
    c = _cred(site)
    if not c:
        return "❌ Vault me '" + site + "' nahi (pc cred add " + site + "|user|pass)"
    _pa().hotkey("ctrl", "l")
    time.sleep(0.5)
    _pa().write(a[1] if len(a) > 1 else site, interval=0.02)
    _pa().press("enter")
    time.sleep(3)
    try:
        from pywinauto import Desktop
        w = Desktop(backend="uia").active_window()
        edits = w.descendants(control_type="Edit")
        if len(edits) >= 2:
            edits[0].set_edit_text(c.get("user", ""))
            edits[1].set_edit_text(c.get("pass", ""))
            _pa().press("enter")
            return "🔑 " + site + " login fill + enter"
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "⚠ Page khula — fields detect nahi huay, 'pc form fill web' se karo"


def web_search(a):
    q = urllib.parse.quote(" ".join(a))
    subprocess.Popen(["start", "", CHROME, "https://www.google.com/search?q=" + q], shell=True)
    return "🔎 Google: " + " ".join(a)


def page_scroll(a):
    n = int(a[0]) if a else 5
    for _ in range(n):
        _pa().scroll(-600)
        time.sleep(0.2)
    return "🔄 " + str(n) + " scrolls"


def extract_text(a):
    from bs4 import BeautifulSoup
    html = _get(a[0])
    txt = BeautifulSoup(html, "lxml").get_text("\n", strip=True)
    p = str(PCA / "tmp" / ("page_" + str(int(time.time())) + ".txt"))
    Path(p).write_text(txt[:200000], encoding="utf-8")
    return "📄 " + str(len(txt)) + " chars → " + p + "\n\n" + txt[:600]


def extract_table(a):
    tables = pd.read_html(_get(a[0]))
    if not tables:
        return "❌ koi table nahi"
    return "📊 Tables: " + str(len(tables)) + "\n" + tables[0].head(8).to_string()[:1500]


def extract_images(a):
    html = _get(a[0])
    urls = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', html)
    base = urllib.parse.urlparse(a[0] if a[0].startswith("http") else "https://" + a[0])
    folder = PCA / "tmp" / "imgs"
    folder.mkdir(exist_ok=True)
    n = 0
    for u in urls[: int(a[1]) if len(a) > 1 else 5]:
        if u.startswith("//"):
            u = "https:" + u
        elif not u.startswith("http"):
            u = base.scheme + "://" + base.netloc + "/" + u.lstrip("/")
        try:
            data = urllib.request.urlopen(
                urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read()
            name = Path(urllib.parse.urlparse(u).path).name or ("img" + str(n) + ".jpg")
            (folder / (str(n) + "_" + name)).write_bytes(data)
            n += 1
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return "🖼 " + str(n) + " images → " + str(folder)


def download_file(a):
    url = a[0]
    dst = _ex(a[1] if len(a) > 1 else str(Path.home() / "Downloads" /
              (Path(urllib.parse.urlparse(url).path).name or "download.bin")))
    data = urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
    Path(dst).write_bytes(data)
    return "⬇ " + str(len(data) // 1024) + "KB → " + dst


def upload_file_web(a):
    try:
        from pywinauto import Desktop
        for w in Desktop(backend="uia").windows():
            try:
                tl = w.window_text().lower()
                if "open" in tl or "file" in tl:
                    w.child_window(control_type="Edit").set_edit_text(_ex(a[0]))
                    _pa().press("enter")
                    return "⬆ Upload path set: " + a[0]
            except Exception as _e:
                continue
    except Exception as e:
        return "❌ " + str(e)
    return "❌ File-Open dialog nahi mila (pehle page par upload button click karo)"


def save_pdf(a):
    out = _ex(a[1] if len(a) > 1 else str(PCA / "tmp" / ("page_" + str(int(time.time())) + ".pdf")))
    url = a[0] if a[0].startswith("http") else "https://" + a[0]
    _sh([CHROME, "--headless=new", "--disable-gpu", "--print-to-pdf=" + out,
         "--no-pdf-header-footer", url], timeout=90)
    if Path(out).exists() and Path(out).stat().st_size > 500:
        return "📄 PDF: " + out + " (" + str(Path(out).stat().st_size // 1024) + "KB)"
    return "❌ print fail"


def web_shot(a):
    out = _ex(a[1] if len(a) > 1 else str(PCA / "tmp" / ("web_" + str(int(time.time())) + ".png")))
    url = a[0] if a[0].startswith("http") else "https://" + a[0]
    _sh([CHROME, "--headless=new", "--disable-gpu", "--screenshot=" + out,
         "--window-size=1400,1000", url], timeout=90)
    return ("📸 " + out) if Path(out).exists() else "❌ fail"


def change_watch_web(a):
    url = a[0]
    last = [None]

    def _w():
        while not _stopped() and not _flag("change_web"):
            time.sleep(60)
            try:
                h = hashlib.md5(_get(url).encode()).hexdigest()
                if last[0] and h != last[0]:
                    notify("OKTIMAS Web Watch", url + " change ho gaya!")
                last[0] = h
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    last[0] = hashlib.md5(_get(url).encode()).hexdigest()
    return start_watch("change_web", _w)


def auto_refresh(a):
    secs = float(a[0]) if a else 30

    def _w():
        while not _stopped() and not _flag("auto_refresh"):
            time.sleep(secs)
            if _fg_is_browser():
                _pa().hotkey("f5")
    return start_watch("auto_refresh", _w)


def popup_block(a):
    return popup_watch(a)


def web_scrape(a):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(_get(a[0]), "lxml")
    sel = a[1] if len(a) > 1 else "h1,h2,h3,p"
    items = [el.get_text(" ", strip=True)[:200] for el in soup.select(sel)][:30]
    return "🕸 " + str(len(items)) + " items:\n" + "\n".join("- " + i for i in items)


# ==================================================== 10. EXCEL
def _wb(path, create=False):
    p = _ex(path)
    if create and not Path(p).exists():
        openpyxl.Workbook().save(p)
    return openpyxl.load_workbook(p)


def _cell(sheetref):
    if "!" in sheetref:
        sh, cell = sheetref.rsplit("!", 1)
        return sh.strip("'"), cell
    return None, sheetref


def xl_open(a):
    subprocess.Popen("start \"\" \"" + _ex(a[0]) + "\"", shell=True)
    return "📊 Open: " + a[0]


def xl_create(a):
    p = _ex(a[0])
    wb = openpyxl.Workbook()
    wb.active.title = a[1] if len(a) > 1 else "Sheet1"
    wb.save(p)
    return "📊 Created: " + p


def xl_read(a):
    wb = _wb(a[0])
    sh, cell = _cell(a[1])
    ws = wb[sh] if sh else wb.active
    return "📊 " + a[1] + " = " + str(ws[cell].value)


def xl_write(a):
    wb = _wb(a[0], create=True)
    sh, cell = _cell(a[1])
    ws = wb[sh] if sh else wb.active
    v = "|".join(a[2:])
    try:
        v = float(v) if "." in v else int(v)
    except ValueError:
        pass
    ws[cell] = v
    wb.save(_ex(a[0]))
    return "✅ " + a[1] + " = " + str(v)


def xl_readrow(a):
    wb = _wb(a[0])
    sh, cell = _cell(a[1])
    ws = wb[sh] if sh else wb.active
    row = int(re.sub(r"\D", "", cell) or 1)
    vals = [ws.cell(row=row, column=c).value for c in range(1, min(ws.max_column, 30) + 1)]
    return "📊 Row " + str(row) + ": " + str(vals)


def xl_writerow(a):
    wb = _wb(a[0], create=True)
    sh, cell = _cell(a[1])
    ws = wb[sh] if sh else wb.active
    row = int(re.sub(r"\D", "", cell) or 1)
    for i, v in enumerate(a[2:]):
        try:
            v = float(v)
        except ValueError:
            pass
        ws.cell(row=row, column=i + 1, value=v)
    wb.save(_ex(a[0]))
    return "✅ Row " + str(row) + " likh di (" + str(len(a) - 2) + " cells)"


def xl_readcol(a):
    import openpyxl.utils as u
    wb = _wb(a[0])
    sh, cell = _cell(a[1])
    ws = wb[sh] if sh else wb.active
    col = u.column_index_from_string(re.sub(r"\d", "", cell) or "A")
    vals = [ws.cell(row=r, column=col).value for r in range(1, min(ws.max_row, 100) + 1)]
    return "📊 Col " + u.get_column_letter(col) + ": " + str(vals[:40])


def xl_writecol(a):
    import openpyxl.utils as u
    wb = _wb(a[0], create=True)
    sh, cell = _cell(a[1])
    ws = wb[sh] if sh else wb.active
    col = u.column_index_from_string(re.sub(r"\d", "", cell) or "A")
    start = int(re.sub(r"\D", "", cell) or 1)
    for i, v in enumerate(a[2:]):
        ws.cell(row=start + i, column=col, value=v)
    wb.save(_ex(a[0]))
    return "✅ Col " + cell + " likh di (" + str(len(a) - 2) + " rows)"


def xl_sheet_copy(a):
    wb = _wb(a[0])
    wb.copy_worksheet(wb[a[1]]).title = a[2]
    wb.save(_ex(a[0]))
    return "✅ Sheet copy: " + a[1] + " → " + a[2]


def xl_sheet_del(a):
    wb = _wb(a[0])
    del wb[a[1]]
    wb.save(_ex(a[0]))
    return "🗑 Sheet: " + a[1]


def xl_sheet_rename(a):
    wb = _wb(a[0])
    wb[a[1]].title = a[2]
    wb.save(_ex(a[0]))
    return "✅ " + a[1] + " → " + a[2]


def _xl_df(path, sheet=None):
    return pd.read_excel(_ex(path), sheet_name=sheet or 0)


def xl_sort(a):
    df = _xl_df(a[0])
    df = df.sort_values(by=a[1], ascending=(len(a) > 2 and a[2] == "asc"))
    df.to_excel(_ex(a[0]), index=False)
    return "✅ Sort by '" + a[1] + "'"


def xl_filter(a):
    df = _xl_df(a[0])
    out = df[df[a[1]].astype(str).str.contains(a[2], case=False, na=False)]
    p = _ex(a[0]).replace(".xlsx", "_filtered.xlsx")
    out.to_excel(p, index=False)
    return "✅ " + str(len(out)) + " rows → " + p


def xl_dedupe(a):
    df = _xl_df(a[0])
    n0 = len(df)
    df.drop_duplicates().to_excel(_ex(a[0]), index=False)
    return "✅ " + str(n0 - len(df.drop_duplicates())) + " duplicate rows hataye"


def xl_merge(a):
    frames = [pd.read_excel(_ex(x)) for x in a[:-1]]
    out = _ex(a[-1])
    pd.concat(frames, ignore_index=True).to_excel(out, index=False)
    return "✅ " + str(len(frames)) + " files merge → " + out


def xl_split(a):
    df = _xl_df(a[0])
    n = int(a[1]) if len(a) > 1 else 2
    base = _ex(a[0]).replace(".xlsx", "")
    for i, part in enumerate(np.array_split(df, n)):
        part.to_excel(base + "_part" + str(i + 1) + ".xlsx", index=False)
    return "✅ " + str(n) + " parts bane"


def csv2xl(a):
    df = pd.read_csv(_ex(a[0]))
    out = _ex(a[1] if len(a) > 1 else a[0].replace(".csv", ".xlsx"))
    df.to_excel(out, index=False)
    return "✅ CSV→Excel: " + out


def xl2csv(a):
    df = _xl_df(a[0])
    out = _ex(a[1] if len(a) > 1 else a[0].replace(".xlsx", ".csv"))
    df.to_csv(out, index=False)
    return "✅ Excel→CSV: " + out


def xl2pdf(a):
    src = _ex(a[0])
    out = _ex(a[1] if len(a) > 1 else src.replace(".xlsx", ".pdf"))
    try:
        import win32com.client
        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = False
        wb = excel.Workbooks.Open(src)
        wb.ExportAsFixedFormat(0, os.path.abspath(out))
        wb.Close(False)
        excel.Quit()
        return "📄 " + out
    except Exception as _e:
        from brain.pc_automation import pdf_create
        return pdf_create([out, _xl_df(src).to_string()[:6000]])


def xl_chart(a):
    from openpyxl.chart import BarChart, LineChart, Reference
    wb = _wb(a[0])
    ws = wb.active
    ch = BarChart() if (len(a) > 3 and a[3] == "bar") else LineChart()
    data = Reference(ws, min_col=2, min_row=1, max_row=min(ws.max_row, 50))
    ch.add_data(data, titles_from_data=True)
    ws.add_chart(ch, "H2")
    wb.save(_ex(a[0]))
    return "📈 Chart add: " + a[0]


def xl_formula(a):
    return xl_write([a[0], a[1], a[2]])


def xl_report(a):
    df = _xl_df(a[0])
    return "📊 REPORT " + Path(a[0]).name + "\nrows=" + str(len(df)) + " cols=" + \
        str(len(df.columns)) + "\n" + df.describe(include="all").to_string()[:1800]


def xl_validate(a):
    df = _xl_df(a[0])
    nulls = df.isnull().sum()
    nulls = nulls[nulls > 0]
    return "✅ Validation:\n" + (nulls.to_string() if len(nulls) else "Sab cells OK, koi null nahi")


def xl_email(a):
    from brain.pc_automation import _mail_send_raw
    df = _xl_df(a[0])
    rep = df.describe().to_string()[:3000]
    return "📧 " + _mail_send_raw(a[1], "Excel report: " + Path(a[0]).name, "<pre>" + rep + "</pre>")


def xl_db(a):
    df = _xl_df(a[0])
    db = sqlite3.connect(_ex(a[1]))
    table = a[2] if len(a) > 2 else "data"
    df.to_sql(table, db, if_exists="append", index=False)
    db.close()
    return "✅ " + str(len(df)) + " rows → sqlite " + a[1] + "." + table
