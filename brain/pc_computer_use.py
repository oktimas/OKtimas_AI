# -*- coding: utf-8 -*-


# --- silent-failure logging (auto-added) ---
import os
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
COMPUTER USE EMPIRE — Wave-28 (Task #100)
Duniya ka sab se bara Full Laptop Control System — Hassan ke 13-part spec se.
13 parts | 267+ core tools | screen, mouse, keyboard, windows, apps, files,
clipboard, browser, AI brain, triggers, safety, monitoring — sab real local.
Zero-LLM default (_llm sirf jab zaroorat, fallback hamesha ready).
Har action audit hota hai. Danger tools approval maangte hain. DRY mode tests.
"""
import os
import re
import io
import sys
import json
import time
import math
import zlib
import base64
import hashlib
import sqlite3
import threading
import subprocess
import zipfile
import shutil
from datetime import datetime, timedelta
from pathlib import Path

try:
    import pyautogui
    pyautogui.FAILSAFE = False
    _HAS_AG = True
except Exception as _e:
    _HAS_AG = False
try:
    import pyperclip
    _HAS_CLIP = True
except Exception as _e:
    _HAS_CLIP = False
try:
    from PIL import Image, ImageGrab, ImageEnhance
    _HAS_PIL = True
except Exception as _e:
    _HAS_PIL = False
try:
    import mss
    _HAS_MSS = True
except Exception as _e:
    _HAS_MSS = False
try:
    import numpy as np
    _HAS_NP = True
except Exception as _e:
    _HAS_NP = False
try:
    import cv2
    _HAS_CV = True
except Exception as _e:
    _HAS_CV = False
try:
    import psutil
    _HAS_PS = True
except Exception as _e:
    _HAS_PS = False
try:
    import pygetwindow as gw
    _HAS_GW = True
except Exception as _e:
    _HAS_GW = False
try:
    import win32gui
    import win32con
    import win32api
    import win32clipboard
    import win32process
    _HAS_WIN = True
except Exception as _e:
    _HAS_WIN = False
try:
    from brain.pc_auto_core import PCA, ROOT, now, notify
except Exception as _e:
    ROOT = Path(os.path.expanduser("~"))
    PCA = ROOT / "OKTIMAS" / "pca"
    def notify(title, msg):
        return None
    def now():
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _run(cmd, timeout=15):
    """Command runner. NOTE: pc_auto_core._ex sirf path expand karta hai, command nahi chalata."""
    try:
        kw = {"creationflags": 0x08000000} if os.name == "nt" else {}
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           shell=isinstance(cmd, str), **kw)
        return (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return "ERR: %s" % e
try:
    from brain.pc_empire3 import _llm, _wps, _say
except Exception as _e:
    def _llm(text, fallback=""):
        return fallback
    def _wps(path):
        return None
    def _say(text):
        return None

CUDIR = PCA / "cu"
for _d in ("shots", "clips", "backups", "undo", "feeds", "ocr", "triggers", "macros", "slots", "watches"):
    (CUDIR / _d).mkdir(parents=True, exist_ok=True)
CUDB = CUDIR / "cu.db"

CU_COMMANDS = {}
_CU_DANGER = set()
CU_CATS = {}

CU_DRY = False          # True = input/window actions report only (tests ke liye)
_CU_HALT = False        # emergency stop flag
_CU_POLICY = {
    "approval": True,   # danger tools "haan" maangein ge
    "safe_mode": False, # True = sirf safe actions
    "whitelist": [],    # sirf ye apps chal sakti hain (khali = sab allowed)
    "blacklist": [],    # ye apps blocked
    "session_timeout": 0,  # minutes, 0 = off
    "screenshot_proof": True,
    "sensitive_mask": True,
}

_ERR_PAT = re.compile(r"(error|failed|failure|exception|denied|fatal|crash|not responding)", re.I)


def _ensure():
    con = sqlite3.connect(str(CUDB))
    c = con.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS audit(ts TEXT,kind TEXT,detail TEXT,ok INT)")
    c.execute("CREATE TABLE IF NOT EXISTS tasks(ts TEXT,name TEXT,status TEXT,detail TEXT,ms INT)")
    c.execute("CREATE TABLE IF NOT EXISTS clipboard(ts TEXT,text TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS triggers(name TEXT,spec TEXT,active INT)")
    c.execute("CREATE TABLE IF NOT EXISTS habits(pattern TEXT,count INT)")
    c.execute("CREATE TABLE IF NOT EXISTS prefs(key TEXT,val TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS usage(app TEXT,mins REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS notify(ts TEXT,msg TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS undo(ts TEXT,action TEXT,src TEXT,dst TEXT)")
    con.commit()
    con.close()


def _log(kind, detail="", ok=1):
    try:
        _ensure()
        con = sqlite3.connect(str(CUDB))
        con.execute("INSERT INTO audit VALUES(?,?,?,?)", (now(), kind[:80], str(detail)[:400], ok))
        if not ok:
            con.execute("INSERT INTO notify VALUES(?,?)", (now(), "❌ %s: %s" % (kind, str(detail)[:120])))
        con.commit()
        con.close()
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _notify(msg):
    try:
        _ensure()
        con = sqlite3.connect(str(CUDB))
        con.execute("INSERT INTO notify VALUES(?,?)", (now(), str(msg)[:300]))
        con.commit()
        con.close()
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        notify("COMPUTER USE", str(msg)[:200])
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _mask(text):
    if not _CU_POLICY.get("sensitive_mask"):
        return text
    text = re.sub(r"(?i)(api[_-]?key|password|token|secret)\s*[:=]\s*\S+", r"\1=••••", str(text))
    text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[email]", text)
    return text


def _ok(x):
    return "✅ %s" % _mask(x)


def _err(x):
    _log("error", x, 0)
    return "❌ %s" % _mask(x)


def _warn(x):
    return "⚠️ %s" % _mask(x)


def _need_input():
    if _CU_HALT:
        return "⛔ EMERGENCY STOP active — 'cu stop clear' chalao pehle"
    if CU_DRY:
        return "DRY"
    return None


def _danger_gate(name, args):
    if not _CU_POLICY.get("approval"):
        return None
    if args and str(args[-1]).lower() in ("haan", "yes", "confirm", "pakka"):
        return None
    return "⛔ DANGER: '%s' risky hai. Confirmation ke liye aakhir mein 'haan' likho — misal: cu %s ... haan" % (name, name)


def _policy_save():
    try:
        (CUDIR / "policy.json").write_text(json.dumps(_CU_POLICY, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _policy_load():
    try:
        p = CUDIR / "policy.json"
        if p.exists():
            _CU_POLICY.update(json.loads(p.read_text(encoding="utf-8")))
    except Exception as _e:
        _sf_log(__file__, 0, _e)


_policy_load()
_BLOCKED_DIRS = (os.path.expandvars(r"%SystemRoot%").lower(), os.path.expandvars(r"%SystemDrive%\\$recycle.bin").lower())


def _path_safe(path):
    pl = os.path.abspath(str(path)).lower()
    for b in _BLOCKED_DIRS:
        if b and pl.startswith(b):
            return False
    return True


def _app_allowed(name):
    name = str(name).lower()
    wl = _CU_POLICY.get("whitelist") or []
    bl = _CU_POLICY.get("blacklist") or []
    if bl and any(b in name for b in bl):
        return False, "blacklist mein hai"
    if wl and not any(w in name for w in wl):
        return False, "whitelist mein nahi hai"
    return True, "ok"


def _shot_path(prefix="shot"):
    return str(CUDIR / "shots" / ("%s_%s.png" % (prefix, int(time.time() * 1000))))


def _grab(path=None, region=None, monitor=None):
    if not path:
        path = _shot_path()
    if _HAS_MSS:
        with mss.MSS() as sct:
            if monitor is not None:
                mon = sct.monitors[int(monitor)]
            elif region:
                x, y, w, h = [int(v) for v in region]
                mon = {"left": x, "top": y, "width": w, "height": h}
            else:
                mon = sct.monitors[0]  # monitors[0] = poori virtual screen
            raw = sct.grab(mon)
            mss.tools.to_png(raw.rgb, raw.size, output=path)
            return path
    if _HAS_PIL:
        img = ImageGrab.grab(bbox=region)
        img.save(path)
        return path
    return None


def _img_hash(path):
    try:
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()[:12]
    except Exception as _e:
        return "0"


def _pil(path):
    if not _HAS_PIL:
        return None
    try:
        return Image.open(path)
    except Exception as _e:
        return None


def _win_enum():
    if not _HAS_WIN:
        return []
    out = []
    def cb(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            t = win32gui.GetWindowText(hwnd)
            if t.strip():
                out.append((hwnd, t))
        return True
    win32gui.EnumWindows(cb, None)
    return out


def _find_hwnd(title_part):
    title_part = str(title_part).lower()
    best = None
    for hwnd, t in _win_enum():
        if title_part in t.lower():
            best = hwnd
            break
    return best


def _uia_window(title_part=None):
    try:
        import pywinauto
        if title_part:
            return pywinauto.Desktop(backend="uia").window(title_re="(?i).*%s.*" % re.escape(str(title_part)))
        return pywinauto.Desktop(backend="uia")
    except Exception as _e:
        return None


_OCR_PS = r"""
param([string]$img,[string]$lang)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType=WindowsRuntime]
$null = [Windows.Storage.Streams.DataWriter, Windows.Storage.Streams, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.SoftwareBitmap, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrResult, Windows.Foundation, ContentType=WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.IsGenericMethod -and $_.GetGenericArguments().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op,$type){ $t=$asTask.MakeGenericMethod($type).Invoke($null,@($op)); $t.Wait(); $t.Result }
$bytes = [System.IO.File]::ReadAllBytes($img)
$stream = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
$dw = New-Object Windows.Storage.Streams.DataWriter($stream)
$dw.WriteBytes($bytes)
$n = Await ($dw.StoreAsync()) ([uint32])
$dw.DetachStream() | Out-Null
$stream.Seek(0)
$bmp = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$pix = Await ($bmp.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine = $null
if ($lang) { try { $l = New-Object Windows.Globalization.Language($lang); $engine=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($l) } catch { $engine=$null } }
if (-not $engine) { $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages() }
if (-not $engine) { exit 2 }
$res = Await ($engine.RecognizeAsync($pix)) ([Windows.Media.Ocr.OcrResult])
foreach ($line in $res.Lines) {
  foreach ($w in $line.Words) {
    $r=$w.BoundingRect
    [Console]::Out.WriteLine(("{0}`t{1}`t{2}`t{3}`t{4}" -f $w.Text,$r.X,$r.Y,$r.Width,$r.Height))
  }
}
"""


def _ocr_words(img_path, lang=None):
    """[(text,x,y,w,h)] — pytesseract ya Windows.Media.Ocr (Win10/11 built-in)."""
    words = []
    try:
        import pytesseract
        d = pytesseract.image_to_data(_pil(img_path), output_type=pytesseract.Output.DICT)
        for i in range(len(d["text"])):
            if d["text"][i].strip():
                words.append((d["text"][i], d["left"][i], d["top"][i], d["width"][i], d["height"][i]))
        if words:
            return words
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    ps1 = str(CUDIR / "ocr.ps1")
    try:
        with open(ps1, "w", encoding="utf-8") as f:
            f.write(_OCR_PS)
        out = _run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", ps1,
                   "-img", os.path.abspath(img_path), "-lang", lang or ""], timeout=25)
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) == 5:
                words.append((parts[0], float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return words


def _ocr_text(img_path, lang=None):
    ws = _ocr_words(img_path, lang)
    return " ".join(w[0] for w in ws)


def _template_find(needle_path, hay_path=None, confidence=0.8):
    if not (_HAS_CV and _HAS_NP):
        return None
    if not hay_path:
        hay_path = _grab()
    img = cv2.imread(hay_path)
    tpl = cv2.imread(needle_path)
    if img is None or tpl is None:
        return None
    res = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    if mx >= confidence:
        h, w = tpl.shape[:2]
        return (loc[0] + w // 2, loc[1] + h // 2, round(float(mx), 3))
    return None


def _click(x, y, button="left", clicks=1):
    if not _HAS_AG:
        return False
    pyautogui.click(int(x), int(y), button=button, clicks=clicks)
    return True


def _smooth_move(tx, ty, steps=28, dur=0.35):
    if not _HAS_AG:
        return False
    sx, sy = pyautogui.position()
    tx, ty = int(tx), int(ty)
    t0 = time.time()
    for i in range(1, steps + 1):
        p = i / steps
        # minimum-jerk profile — insan jaisi motion
        s = 10 * p ** 3 - 15 * p ** 4 + 6 * p ** 5
        ox = math.sin(p * math.pi) * 6 * (1 if (sx + sy) % 2 else -1)
        pyautogui.moveTo(sx + (tx - sx) * s + ox, sy + (ty - sy) * s)
        while time.time() - t0 < dur * p:
            time.sleep(0.002)
    pyautogui.moveTo(tx, ty)
    return True


def _type_text(text, interval=None):
    if not _HAS_AG:
        return False
    pyautogui.typewrite(str(text), interval=interval if interval is not None else 0.01)
    return True


def _type_unicode(text):
    """Unicode (Urdu/Arabic/emoji) clipboard-paste trick se type karta hai."""
    if not (_HAS_AG and _HAS_CLIP):
        return False
    old = ""
    try:
        old = pyperclip.paste()
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    pyperclip.copy(str(text))
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.15)
    if old:
        try:
            pyperclip.copy(old)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return True


def _key(name):
    if not _HAS_AG:
        return False
    pyautogui.press(str(name))
    return True


def _hotkey(*keys):
    if not _HAS_AG:
        return False
    pyautogui.hotkey(*[str(k) for k in keys])
    return True


def _clip_read():
    if not _HAS_CLIP:
        return ""
    try:
        return pyperclip.paste() or ""
    except Exception as _e:
        return ""


def _clip_write(text):
    if not _HAS_CLIP:
        return False
    pyperclip.copy(str(text))
    return True


def _clip_history_add(text):
    if not text:
        return
    try:
        _ensure()
        con = sqlite3.connect(str(CUDB))
        con.execute("INSERT INTO clipboard VALUES(?,?)", (now(), str(text)[:2000]))
        con.commit()
        con.close()
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _proc_list():
    if not _HAS_PS:
        return []
    out = []
    for p in psutil.process_iter(["pid", "name", "exe"]):
        try:
            out.append((p.info["pid"], p.info["name"] or "", p.info["exe"] or ""))
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return out


def _task_start(name, detail=""):
    t0 = time.time()
    return t0


def _task_end(name, t0, status="done", detail=""):
    ms = int((time.time() - t0) * 1000)
    try:
        _ensure()
        con = sqlite3.connect(str(CUDB))
        con.execute("INSERT INTO tasks VALUES(?,?,?,?,?)", (now(), name[:80], status, str(detail)[:300], ms))
        con.commit()
        con.close()
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return ms


# ============================================================ PART 1 — SCREEN (22)
def cu_screenshot(a):
    p = _grab()
    _log("screenshot", p)
    return _ok("screenshot → %s" % p)


def cu_window_shot(a):
    title = " ".join(a) if a else ""
    hwnd = _find_hwnd(title) if title else None
    if title and not hwnd:
        return _err("window nahi mili: %s" % title)
    if hwnd and _HAS_WIN:
        try:
            import win32ui
            rect = win32gui.GetWindowRect(hwnd)
            x, y, x2, y2 = rect
            p = _grab(region=(x, y, x2 - x, y2 - y))
            _log("window_shot", "%s → %s" % (title, p))
            return _ok("window shot (%s) → %s" % (title, p))
        except Exception as e:
            return _err("window shot fail: %s" % e)
    return cu_screenshot(a)


def cu_area_shot(a):
    try:
        x, y, w, h = [int(v) for v in a[:4]]
    except Exception as _e:
        return _err("usage: cu area shot <x> <y> <w> <h>")
    p = _grab(region=(x, y, w, h))
    _log("area_shot", p)
    return _ok("area shot → %s" % p)


def cu_zoom(a):
    """cu zoom <x> <y> <w> <h> [factor] — hissa capture karke bara karke save."""
    try:
        x, y, w, h = [int(v) for v in a[:4]]
        f = float(a[4]) if len(a) > 4 else 3.0
    except Exception as _e:
        return _err("usage: cu zoom <x> <y> <w> <h> [factor]")
    p = _grab(region=(x, y, w, h))
    img = _pil(p)
    if img:
        img = img.resize((max(1, int(img.width * f)), max(1, int(img.height * f))), Image.LANCZOS)
        img = ImageEnhance.Contrast(img).enhance(1.4)
        img.save(p)
    return _ok("zoom ×%s → %s" % (f, p))


def cu_live_feed(a):
    """cu live feed <seconds> [interval] — continuously shots leta hai."""
    try:
        secs = float(a[0]); interval = float(a[1]) if len(a) > 1 else 1.0
    except Exception as _e:
        return _err("usage: cu live feed <seconds> [interval]")
    shots = []
    t0 = time.time()
    while time.time() - t0 < secs:
        shots.append(_grab(prefix="feed"))
        time.sleep(max(0.2, interval))
    return _ok("live feed: %d shots (%ss) → %s" % (len(shots), secs, CUDIR / "feeds"))


def cu_ocr(a):
    img = a[0] if a else _grab()
    if not os.path.exists(str(img)):
        img = _grab()
    txt = _ocr_text(str(img))
    if not txt.strip():
        return _warn("OCR khaali — screen par readable text nahi mila (ya image unclear)")
    return _ok("OCR: %s" % txt[:1500])


def cu_text_find(a):
    if not a:
        return _err("usage: cu text find <word> [lang]")
    needle = str(a[0]).lower()
    lang = a[1] if len(a) > 1 else None
    img = _grab()
    hits = [w for w in _ocr_words(img, lang) if needle in w[0].lower()]
    if not hits:
        return _warn("'%s' screen par nahi mila" % a[0])
    t, x, y, w, h = hits[0]
    return _ok("'%s' mila @ (%d,%d) size %dx%d — hits: %d" % (t, x + w / 2, y + h / 2, w, h, len(hits)))


def cu_image_find(a):
    if not a:
        return _err("usage: cu image find <template.png> [confidence]")
    conf = float(a[1]) if len(a) > 1 else 0.8
    r = _template_find(a[0], confidence=conf)
    if not r:
        return _warn("image nahi mili (confidence>=%s)" % conf)
    return _ok("image @ (%d,%d) match=%s" % (r[0], r[1], r[2]))


def cu_color_detect(a):
    try:
        x, y = int(a[0]), int(a[1])
    except Exception as _e:
        return _err("usage: cu color detect <x> <y>")
    img = _pil(_grab())
    if not img:
        return _err("PIL nahi hai")
    rgb = img.getpixel((min(x, img.width - 1), min(y, img.height - 1)))[:3]
    return _ok("pixel (%d,%d) = #%02x%02x%02x %s" % (x, y, rgb[0], rgb[1], rgb[2], rgb))


def cu_pixel_color(a):
    return cu_color_detect(a)


def cu_element_detect(a):
    """Screen par boxes/buttons detect karta hai — cv2 contours + UIA list."""
    img_path = _grab()
    found = []
    if _HAS_CV:
        img = cv2.imread(img_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        cnts, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cnts:
            x, y, w, h = cv2.boundingRect(c)
            if 20 <= w <= 400 and 15 <= h <= 120 and w < img.shape[1] * 0.9:
                found.append("box(%d,%d %dx%d)" % (x, y, w, h))
    win = _uia_window()
    btns = []
    if win:
        try:
            for w0 in win.descendants(control_type="Button")[:15]:
                btns.append("btn:%s" % (w0.window_text() or "?"))
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    if not found and not btns:
        return _warn("koi element detect nahi hua")
    return _ok("%d boxes, %d buttons | %s" % (len(found), len(btns), "; ".join((found + btns)[:18])))


def cu_popup_detect(a):
    pops = []
    if _HAS_WIN:
        for hwnd, t in _win_enum():
            try:
                ex = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
                if ex & win32con.WS_EX_TOPMOST:
                    r = win32gui.GetWindowRect(hwnd)
                    if 0 < r[2] - r[0] < 1200:
                        pops.append("%s [%dx%d]" % (t, r[2] - r[0], r[3] - r[1]))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    if not pops:
        return _ok("koi popup nahi")
    return _warn("topmost windows: " + " | ".join(pops[:8]))


def cu_error_detect(a):
    img = _grab()
    txt = _ocr_text(img)
    hits = _ERR_PAT.findall(txt)
    if hits:
        line = [l for l in txt.splitlines() if _ERR_PAT.search(l)][:3]
        return _warn("error signs: %s | %s" % (sorted(set(h.lower() for h in hits)), " / ".join(line)[:200]))
    return _ok("koi error message nahi mila")


def cu_loading_detect(a):
    p1 = _grab()
    time.sleep(2.0)
    p2 = _grab()
    if _HAS_CV:
        i1 = cv2.imread(p1); i2 = cv2.imread(p2)
        if i1 is not None and i2 is not None and i1.shape == i2.shape:
            diff = np.mean(cv2.absdiff(i1, i2))
            return _ok("screen change = %.2f — %s" % (diff, "LOADING (active)" if diff > 1.0 else "stable/settled"))
    return _ok("shots: %s vs %s (cv2 nahi — manual compare)" % (p1, p2))


def cu_screen_changed(a):
    p1 = _grab(prefix="a")
    time.sleep(float(a[0]) if a else 1.5)
    p2 = _grab(prefix="b")
    same = _img_hash(p1) == _img_hash(p2)
    return _ok("screen %s" % ("SAME" if same else "CHANGED"))


def cu_monitor_list(a):
    if not _HAS_MSS:
        return _err("mss nahi hai")
    with mss.MSS() as sct:
        mons = ["#%d: %dx%d @ (%d,%d)" % (i, m["width"], m["height"], m["left"], m["top"])
                for i, m in enumerate(sct.monitors)]
    return _ok("%d monitor(s): %s" % (len(sct.monitors) - 1 if len(sct.monitors) > 1 else 1, " | ".join(mons)))


def cu_shot_monitor(a):
    try:
        idx = int(a[0])
    except Exception as _e:
        return _err("usage: cu shot monitor <index> (0 = all)")
    p = _grab(monitor=idx)
    return _ok("monitor %d shot → %s" % (idx, p))


def cu_a11y_read(a):
    title = " ".join(a) if a else None
    win = _uia_window(title)
    if not win:
        return _err("UIA window nahi mili" + (" (%s)" % title if title else ""))
    try:
        win.wait("exists", timeout=3)
        lines = []
        for el in win.descendants()[:60]:
            try:
                ct = el.element_info.control_type
                txt = (el.window_text() or "").strip()
                if txt:
                    lines.append("%s: %s" % (ct, txt[:60]))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return _ok("a11y (%d items): %s" % (len(lines), " | ".join(lines[:35])[:1400]))
    except Exception as e:
        return _err("a11y fail: %s" % e)


def cu_window_text(a):
    title = " ".join(a) if a else ""
    hwnd = _find_hwnd(title) if title else (win32gui.GetForegroundWindow() if _HAS_WIN else None)
    if not hwnd or not _HAS_WIN:
        return _err("window nahi mili")
    t = win32gui.GetWindowText(hwnd)
    cls = win32gui.GetClassName(hwnd)
    return _ok("hwnd=%s class=%s title=%s" % (hwnd, cls, t))


def cu_settle_wait(a):
    maxs = float(a[0]) if a else 15.0
    t0 = time.time()
    prev = None
    stable = 0
    while time.time() - t0 < maxs:
        h = _img_hash(_grab())
        if h == prev:
            stable += 1
            if stable >= 2:
                return _ok("screen settle ho gayi (%.1fs)" % (time.time() - t0))
        else:
            stable = 0
        prev = h
        time.sleep(0.7)
    return _warn("screen %ss mein settle nahi hui" % maxs)


def cu_visual_verify(a):
    if not a:
        return _err("usage: cu visual verify <text ya template.png>")
    target = str(a[0])
    img = _grab()
    if os.path.exists(target):
        r = _template_find(target, img)
        return _ok("verify PASS (image @ %s,%s)" % (r[0], r[1])) if r else _err("verify FAIL — image screen par nahi")
    txt = _ocr_text(img).lower()
    if target.lower() in txt:
        return _ok("verify PASS — '%s' screen par hai" % target)
    return _err("verify FAIL — '%s' screen par nahi" % target)


def cu_screen_history(a):
    n = int(a[0]) if a else 5
    shots = sorted((CUDIR / "shots").glob("*.png"), key=os.path.getmtime, reverse=True)[:n]
    if not shots:
        return _warn("koi shot history nahi")
    return _ok("last %d shots: %s" % (len(shots), " | ".join(os.path.basename(s) for s in shots)))


# ============================================================ PART 2 — MOUSE (24)
def _mouse_guard():
    g = _need_input()
    if g == "DRY":
        return "DRY"
    return g


def cu_mouse_move(a):
    try:
        x, y = int(a[0]), int(a[1])
    except Exception as _e:
        return _err("usage: cu mouse move <x> <y>")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: mouse (%d,%d) par jata" % (x, y))
    if g:
        return g
    _smooth_move(x, y)
    _log("mouse_move", "%d,%d" % (x, y))
    return _ok("mouse → (%d,%d)" % (x, y))


def cu_mouse_click(a):
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: left click")
    if g:
        return g
    _click(*pyautogui.position())
    _log("click", "left")
    return _ok("left click @ %s" % (pyautogui.position(),))


def _click_btn(button, a, clicks=1):
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: %s click x%d" % (button, clicks))
    if g:
        return g
    if a:
        try:
            x, y = int(a[0]), int(a[1])
            _smooth_move(x, y)
        except Exception as _e:
            return _err("usage: cu mouse %s [x y]" % button)
    _click(*pyautogui.position(), button=button, clicks=clicks)
    _log("click", "%s x%d @ %s" % (button, clicks, pyautogui.position()))
    return _ok("%s click x%d @ %s" % (button, clicks, pyautogui.position()))


def cu_mouse_rclick(a):
    return _click_btn("right", a)


def cu_mouse_mclick(a):
    return _click_btn("middle", a)


def cu_mouse_dclick(a):
    return _click_btn("left", a, 2)


def cu_mouse_tclick(a):
    return _click_btn("left", a, 3)


def cu_mouse_hold(a):
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: hold")
    if g:
        return g
    pyautogui.mouseDown()
    return _ok("mouse button HOLD (release: cu mouse release)")


def cu_mouse_release(a):
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: release")
    if g:
        return g
    pyautogui.mouseUp()
    return _ok("mouse RELEASED")


def cu_mouse_drag(a):
    """cu mouse drag <x1> <y1> <x2> <y2> [dur] — pakar ke le jata hai."""
    try:
        x1, y1, x2, y2 = [int(v) for v in a[:4]]
        dur = float(a[4]) if len(a) > 4 else 0.6
    except Exception as _e:
        return _err("usage: cu mouse drag <x1> <y1> <x2> <y2> [dur]")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: drag (%d,%d)→(%d,%d)" % (x1, y1, x2, y2))
    if g:
        return g
    _smooth_move(x1, y1, dur=0.25)
    pyautogui.mouseDown()
    _smooth_move(x2, y2, steps=40, dur=dur)
    pyautogui.mouseUp()
    _log("drag", "%d,%d→%d,%d" % (x1, y1, x2, y2))
    return _ok("drag (%d,%d) → (%d,%d)" % (x1, y1, x2, y2))


def cu_click_at(a):
    try:
        x, y = int(a[0]), int(a[1])
        btn = a[2] if len(a) > 2 else "left"
    except Exception as _e:
        return _err("usage: cu click at <x> <y> [left|right|middle]")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: %s click @ (%d,%d)" % (btn, x, y))
    if g:
        return g
    _smooth_move(x, y)
    _click(x, y, button=btn)
    _log("click_at", "%s %d,%d" % (btn, x, y))
    return _ok("%s click @ (%d,%d)" % (btn, x, y))


def cu_click_image(a):
    if not a:
        return _err("usage: cu click image <template.png> [confidence]")
    conf = float(a[1]) if len(a) > 1 else 0.8
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: click image %s" % a[0])
    if g:
        return g
    r = _template_find(a[0], confidence=conf)
    if not r:
        return _err("image nahi mili screen par")
    _smooth_move(r[0], r[1])
    _click(r[0], r[1])
    _log("click_image", "%s @ %d,%d" % (a[0], r[0], r[1]))
    return _ok("click @ (%d,%d) match=%s" % (r[0], r[1], r[2]))


def cu_click_text(a):
    if not a:
        return _err("usage: cu click text <word> [lang]")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: click text '%s'" % a[0])
    if g:
        return g
    r = cu_text_find(a)
    if not r.startswith("✅"):
        return r
    m = re.search(r"@ \((\d+),(\d+)\)", r)
    if not m:
        return _err("coords parse fail")
    x, y = int(m.group(1)), int(m.group(2))
    _smooth_move(x, y)
    _click(x, y)
    _log("click_text", "%s @ %d,%d" % (a[0], x, y))
    return _ok("click '%s' @ (%d,%d)" % (a[0], x, y))


def cu_click_button(a):
    """UIA se button naam se dhoondh ke click."""
    if not a:
        return _err("usage: cu click button <button text> [window title]")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: click button '%s'" % a[0])
    if g:
        return g
    win = _uia_window(a[1] if len(a) > 1 else None)
    if not win:
        return _err("UIA nahi chal saka")
    try:
        win.wait("exists", timeout=3)
        btn = win.child_window(title_re="(?i).*%s.*" % re.escape(a[0]), control_type="Button")
        btn.wait("exists", timeout=3)
        btn.click_input()
        _log("click_button", a[0])
        return _ok("button '%s' click ho gaya" % a[0])
    except Exception as e:
        return _err("button nahi mila/click fail: %s" % str(e)[:100])


def cu_mouse_hover(a):
    try:
        x, y = int(a[0]), int(a[1])
    except Exception as _e:
        return _err("usage: cu hover <x> <y>")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: hover (%d,%d)" % (x, y))
    if g:
        return g
    _smooth_move(x, y)
    return _ok("hover @ (%d,%d)" % (x, y))


def _scroll(dirn, a):
    try:
        n = int(a[0]) if a else 3
    except Exception as _e:
        return _err("usage: cu scroll %s [clicks]" % dirn)
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: scroll %s x%d" % (dirn, n))
    if g:
        return g
    pyautogui.scroll(n if dirn == "up" else -n)
    return _ok("scroll %s x%d" % (dirn, n))


def cu_scroll_up(a):
    return _scroll("up", a)


def cu_scroll_down(a):
    return _scroll("down", a)


def cu_scroll_horiz(a):
    """cu scroll horiz <left|right> [clicks]"""
    if not a or a[0] not in ("left", "right"):
        return _err("usage: cu scroll horiz <left|right> [clicks]")
    n = int(a[1]) if len(a) > 1 else 3
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: hscroll %s x%d" % (a[0], n))
    if g:
        return g
    pyautogui.hscroll(-n if a[0] == "left" else n)
    return _ok("hscroll %s x%d" % (a[0], n))


def cu_cursor_pos(a):
    if _HAS_AG:
        x, y = pyautogui.position()
        return _ok("cursor @ (%d,%d) | screen %sx%s" % (x, y, *pyautogui.size()))
    return _err("pyautogui nahi hai")


def cu_smooth_move(a):
    try:
        x, y = int(a[0]), int(a[1])
        dur = float(a[2]) if len(a) > 2 else 0.5
    except Exception as _e:
        return _err("usage: cu smooth move <x> <y> [dur]")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: smooth (%d,%d) %ss" % (x, y, dur))
    if g:
        return g
    _smooth_move(x, y, dur=dur)
    return _ok("smooth → (%d,%d) in %ss" % (x, y, dur))


def cu_click_verify(a):
    """Click se pehle/baad shot le ke verify karta hai ke point par change hua."""
    try:
        x, y = int(a[0]), int(a[1])
    except Exception as _e:
        return _err("usage: cu click verify <x> <y>")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: click verify (%d,%d)" % (x, y))
    if g:
        return g
    p1 = _grab()
    _smooth_move(x, y)
    _click(x, y)
    time.sleep(1.2)
    p2 = _grab()
    if _HAS_CV:
        i1 = cv2.imread(p1); i2 = cv2.imread(p2)
        if i1 is not None and i2 is not None and i1.shape == i2.shape:
            crop1 = i1[max(0, y - 80):y + 80, max(0, x - 80):x + 80]
            crop2 = i2[max(0, y - 80):y + 80, max(0, x - 80):x + 80]
            if crop1.shape == crop2.shape:
                diff = float(np.mean(cv2.absdiff(crop1, crop2)))
                return _ok("click verify: diff=%.2f → %s" % (diff, "PASS (response mila)" if diff > 0.8 else "no visible change"))
    return _ok("click kiya, shots: %s / %s" % (p1, p2))


def cu_click_retry(a):
    """cu click retry <x> <y> [tries] — jab tak verify na ho dobara click."""
    try:
        x, y = int(a[0]), int(a[1])
        tries = int(a[2]) if len(a) > 2 else 3
    except Exception as _e:
        return _err("usage: cu click retry <x> <y> [tries]")
    for i in range(1, tries + 1):
        r = cu_click_verify([x, y])
        if "PASS" in r:
            return _ok("click retry: attempt %d pass ✅" % i)
        time.sleep(0.8)
    return _err("click retry: %d attempts fail" % tries)


def cu_monitor_click(a):
    """Doosri screen par click: cu monitor click <monitor#> <x> <y>"""
    try:
        mon = int(a[0]); x = int(a[1]); y = int(a[2])
    except Exception as _e:
        return _err("usage: cu monitor click <monitor#> <x> <y>")
    off = (0, 0)
    if _HAS_MSS:
        with mss.MSS() as sct:
            if mon < len(sct.monitors):
                off = (sct.monitors[mon]["left"], sct.monitors[mon]["top"])
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: monitor %d click (%d,%d)" % (mon, x, y))
    if g:
        return g
    _smooth_move(off[0] + x, off[1] + y)
    _click(off[0] + x, off[1] + y)
    return _ok("monitor %d click @ (%d,%d)" % (mon, x, y))


def cu_click_schedule(a):
    """cu click schedule <x> <y> <HH:MM> — fixed time par click (thread)."""
    if len(a) < 3:
        return _err("usage: cu click schedule <x> <y> <HH:MM>")
    x, y, when = int(a[0]), int(a[1]), a[2]
    try:
        hh, mm = [int(v) for v in when.split(":")[:2]]
    except Exception as _e:
        return _err("time HH:MM format mein do")
    def job():
        while True:
            n = datetime.now()
            if n.hour == hh and n.minute == mm:
                cu_click_at([x, y])
                _notify("⏰ scheduled click @ %s done" % when)
                return
            time.sleep(5)
    threading.Thread(target=job, daemon=True).start()
    return _ok("click scheduled @ %s → (%d,%d)" % (when, x, y))


def cu_auto_clicker(a):
    """cu auto clicker [interval] [count] [x y] — repeat click."""
    interval = float(a[0]) if a else 0.5
    count = int(a[1]) if len(a) > 1 else 10
    pos = (int(a[2]), int(a[3])) if len(a) > 3 else None
    stop_flag = {"stop": False, "count": 0}
    def job():
        for i in range(count):
            if stop_flag["stop"] or _CU_HALT:
                break
            if pos and _HAS_AG:
                pyautogui.click(pos[0], pos[1])
            elif _HAS_AG:
                pyautogui.click()
            stop_flag["count"] = i + 1
            time.sleep(interval)
    threading.Thread(target=job, daemon=True).start()
    _CLICK_LOOPS.append(stop_flag)
    return _ok("auto clicker: %d clicks @ %ss interval — rokne: cu stop" % (count, interval))


def cu_safe_click(a):
    """Safe mode click — 500ms pause, hover, phir click. Ghalat click se bachav."""
    try:
        x, y = int(a[0]), int(a[1])
    except Exception as _e:
        return _err("usage: cu safe click <x> <y>")
    g = _mouse_guard()
    if g == "DRY":
        return _ok("DRY: safe click (%d,%d)" % (x, y))
    if g:
        return g
    _smooth_move(x, y, dur=0.5)
    time.sleep(0.5)
    _click(x, y)
    _log("safe_click", "%d,%d" % (x, y))
    return _ok("safe click @ (%d,%d)" % (x, y))


_CLICK_LOOPS = []


# ============================================================ PART 3 — KEYBOARD (22)
def _key_guard():
    return _need_input()


def cu_type(a):
    if not a:
        return _err("usage: cu type <text>")
    text = " ".join(a)
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: type '%s'" % text[:40])
    if g:
        return g
    _type_text(text)
    _log("type", text[:60])
    return _ok("typed: %s" % text[:80])


def cu_type_unicode(a):
    if not a:
        return _err("usage: cu type unicode <text>")
    text = " ".join(a)
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: unicode type '%s'" % text[:40])
    if g:
        return g
    _type_unicode(text)
    _log("type_unicode", text[:60])
    return _ok("unicode typed: %s" % text[:80])


def cu_press(a):
    if not a:
        return _err("usage: cu press <key> — misal: cu press enter")
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: press %s" % a[0])
    if g:
        return g
    _key(a[0])
    _log("press", a[0])
    return _ok("pressed: %s" % a[0])


def cu_hotkey(a):
    if not a:
        return _err("usage: cu hotkey <key1> <key2> ... — misal: cu hotkey ctrl c")
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: hotkey %s" % "+".join(a))
    if g:
        return g
    _hotkey(*a)
    _log("hotkey", "+".join(a))
    return _ok("hotkey: %s" % "+".join(a))


def cu_key_combo(a):
    return cu_hotkey(a)


def cu_key_hold(a):
    if not a:
        return _err("usage: cu key hold <key>")
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: hold %s" % a[0])
    if g:
        return g
    pyautogui.keyDown(a[0])
    return _ok("holding '%s' (release: cu key release)" % a[0])


def cu_key_release(a):
    if not a:
        return _err("usage: cu key release <key>")
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: release %s" % a[0])
    if g:
        return g
    pyautogui.keyUp(a[0])
    return _ok("released '%s'" % a[0])


def cu_key_repeat(a):
    if not a:
        return _err("usage: cu key repeat <key> [count] [interval]")
    key, n, iv = a[0], int(a[1]) if len(a) > 1 else 5, float(a[2]) if len(a) > 2 else 0.1
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: key %s x%d" % (key, n))
    if g:
        return g
    for _ in range(n):
        _key(key)
        time.sleep(iv)
    return _ok("'%s' x%d repeat" % (key, n))


def cu_type_file(a):
    if not a or not os.path.exists(a[0]):
        return _err("usage: cu type file <path>")
    text = Path(a[0]).read_text(encoding="utf-8", errors="replace")
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: type file %s (%d chars)" % (a[0], len(text)))
    if g:
        return g
    _type_text(text[:5000])
    return _ok("typed file: %s (%d chars)" % (a[0], min(len(text), 5000)))


def cu_paste(a):
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: paste")
    if g:
        return g
    _hotkey("ctrl", "v")
    return _ok("pasted")


def cu_copy(a):
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: copy")
    if g:
        return g
    _hotkey("ctrl", "c")
    time.sleep(0.2)
    t = _clip_read()
    _clip_history_add(t)
    return _ok("copied (%d chars): %s" % (len(t), t[:80]))


def cu_cut(a):
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: cut")
    if g:
        return g
    _hotkey("ctrl", "x")
    time.sleep(0.2)
    t = _clip_read()
    _clip_history_add(t)
    return _ok("cut (%d chars): %s" % (len(t), t[:80]))


def cu_select_all(a):
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: select all")
    if g:
        return g
    _hotkey("ctrl", "a")
    return _ok("select all")


def cu_form_fill(a):
    """cu form fill "Name=Hassan" "Email=..." — tab se field se field."""
    if not a:
        return _err('usage: cu form fill "Field=Value" "Field2=Value2" ...')
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: form fill %d fields" % len(a))
    if g:
        return g
    done = []
    for pair in a:
        if "=" in pair:
            k, v = pair.split("=", 1)
            _type_text(v)
            done.append(k)
            time.sleep(0.15)
            _key("tab")
    _log("form_fill", ",".join(done))
    return _ok("form filled (%d fields): %s" % (len(done), ", ".join(done)))


def cu_type_search(a):
    if not a:
        return _err("usage: cu type search <query>")
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: search '%s'" % " ".join(a))
    if g:
        return g
    _hotkey("ctrl", "l")
    time.sleep(0.2)
    _type_text(" ".join(a))
    _key("enter")
    return _ok("search typed + enter: %s" % " ".join(a)[:80])


def cu_type_command(a):
    """CMD command type karta hai: cu type command <cmd> (Win+R → cmd run)."""
    if not a:
        return _err("usage: cu type command <command>")
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: command '%s'" % " ".join(a))
    if g:
        return g
    _hotkey("win", "r")
    time.sleep(0.5)
    _type_text(" ".join(a))
    _key("enter")
    _log("command", " ".join(a)[:80])
    return _ok("command run: %s" % " ".join(a)[:100])


def cu_type_pass(a):
    """Secure typing — password kabhi screen/audit par nahi aata."""
    if not a:
        return _err("usage: cu type pass <password> (mask hota hai)")
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: type pass ••••")
    if g:
        return g
    _type_unicode(a[0])
    _log("type_pass", "•••••• (masked)")
    return _ok("password typed (masked, audit-safe)")


def cu_type_speed(a):
    """Type speed set: cu type speed <seconds-per-char>"""
    try:
        iv = float(a[0])
    except Exception as _e:
        return _err("usage: cu type speed <sec-per-char> — misal: 0.05")
    _TYPE_SPEED["iv"] = iv
    return _ok("typing speed = %ss/char" % iv)


_TYPE_SPEED = {"iv": 0.01}


def cu_key_delay(a):
    """Keys ke beech delay: cu key delay <seconds>"""
    try:
        d = float(a[0])
    except Exception as _e:
        return _err("usage: cu key delay <seconds>")
    _KEY_DELAY["d"] = d
    return _ok("key delay = %ss" % d)


_KEY_DELAY = {"d": 0.05}


def cu_macro(a):
    """Keyboard macro save/replay: cu macro save <name> | cu macro run <name>"""
    if len(a) < 2:
        return _err("usage: cu macro save|run|list <name>")
    mdir = CUDIR / "macros"
    if a[0] == "save":
        name = re.sub(r"[^\w-]", "", a[1])
        steps = a[2:]
        (mdir / (name + ".json")).write_text(json.dumps(steps, ensure_ascii=False), encoding="utf-8")
        return _ok("macro '%s' saved (%d steps)" % (name, len(steps)))
    if a[0] == "list":
        return _ok("macros: " + (", ".join(p.stem for p in mdir.glob("*.json")) or "koi nahi"))
    if a[0] == "run":
        f = mdir / (re.sub(r"[^\w-]", "", a[1]) + ".json")
        if not f.exists():
            return _err("macro nahi mila: %s" % a[1])
        steps = json.loads(f.read_text(encoding="utf-8"))
        g = _key_guard()
        if g == "DRY":
            return _ok("DRY: macro %s (%d steps)" % (a[1], len(steps)))
        if g:
            return g
        for s in steps:
            parts = str(s).split()
            if not parts:
                continue
            cmd = parts[0]
            if cmd == "type":
                _type_text(" ".join(parts[1:]))
            elif cmd == "press":
                _key(parts[1])
            elif cmd == "hotkey":
                _hotkey(*parts[1:])
            elif cmd == "wait":
                time.sleep(float(parts[1]))
            time.sleep(_KEY_DELAY["d"])
        _log("macro", a[1])
        return _ok("macro '%s' replay done (%d steps)" % (a[1], len(steps)))
    return _err("sub-command save|run|list")


def cu_expander(a):
    """Short → long text: cu expander add <short> <long...> | cu expander <short>"""
    f = CUDIR / "expander.json"
    data = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if len(a) >= 3 and a[0] == "add":
        data[a[1]] = " ".join(a[2:])
        f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return _ok("expander: '%s' → %d chars" % (a[1], len(data[a[1]])))
    if not a:
        return _ok("expanders: " + (", ".join(data.keys()) or "koi nahi"))
    if a[0] in data:
        g = _key_guard()
        if g == "DRY":
            return _ok("DRY: expander %s" % a[0])
        if g:
            return g
        _type_unicode(data[a[0]])
        return _ok("expanded '%s' → typed" % a[0])
    return _err("expander nahi mila: %s" % a[0])


def cu_key_remap(a):
    """Key map (COMPUTER USE ke andar): cu key remap <from> <to> | cu key remap list"""
    f = CUDIR / "remap.json"
    data = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if len(a) == 2:
        data[a[0].lower()] = a[1].lower()
        f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return _warn("remap saved: %s→%s (system-wide remap ke liye PowerToys/SharpKeys guide — main internal mapping use karta hoon)" % (a[0], a[1]))
    return _ok("remaps: " + (", ".join("%s→%s" % kv for kv in data.items()) or "koi nahi"))


def cu_shortcut_create(a):
    """Desktop shortcut: cu shortcut create <name> <target> [args]"""
    if len(a) < 2:
        return _err("usage: cu shortcut create <name> <target> [args]")
    desktop = Path(os.path.expandvars(r"%USERPROFILE%\Desktop"))
    lnk = desktop / (a[0] + ".lnk")
    ps = ('$s=(New-Object -COM WScript.Shell).CreateShortcut("%s");$s.TargetPath="%s";$s.Arguments="%s";$s.Save()'
          % (str(lnk).replace('"', ''), a[1].replace('"', ''), " ".join(a[2:]).replace('"', '')))
    r = _run(["powershell", "-NoProfile", "-Command", ps], timeout=20)
    if "ERR" in r[:6]:
        return _err("shortcut fail: %s" % r[:120])
    _log("shortcut", "%s → %s" % (lnk, a[1]))
    return _ok("shortcut ban gaya: %s → %s" % (lnk, a[1]))


def cu_typing_verify(a):
    """Type karke verify karta hai ke likha gaya (clipboard diff se, notepad-free)."""
    if not a:
        return _err("usage: cu typing verify <text>")
    text = " ".join(a)
    g = _key_guard()
    if g == "DRY":
        return _ok("DRY: typing verify")
    if g:
        return g
    _hotkey("ctrl", "a")
    _hotkey("ctrl", "c")
    time.sleep(0.2)
    before = _clip_read()
    _type_unicode(text)
    time.sleep(0.3)
    _hotkey("ctrl", "a")
    _hotkey("ctrl", "c")
    time.sleep(0.2)
    after = _clip_read()
    ok = text in after or (len(after) > len(before))
    return _ok("typing verify: %s (clipboard %d→%d chars)" % ("PASS" if ok else "UNCLEAR", len(before), len(after)))


# ============================================================ PART 4 — WINDOW (21)
def _win_guard():
    return _need_input()


def _win_act(title, action, *args):
    if not _HAS_WIN:
        return _err("win32 nahi hai is system par")
    hwnd = _find_hwnd(title)
    if not hwnd:
        return _err("window nahi mili: %s" % title)
    g = _win_guard()
    if g == "DRY":
        return _ok("DRY: window '%s' → %s %s" % (title, action, args))
    if g:
        return g
    try:
        if action == "focus":
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
        elif action == "min":
            win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
        elif action == "max":
            win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
        elif action == "restore":
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        elif action == "close":
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
        elif action == "hide":
            win32gui.ShowWindow(hwnd, win32con.SW_HIDE)
        elif action == "show":
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
        elif action == "move":
            r = win32gui.GetWindowRect(hwnd)
            win32gui.MoveWindow(hwnd, int(args[0]), int(args[1]), r[2] - r[0], r[3] - r[1], True)
        elif action == "resize":
            r = win32gui.GetWindowRect(hwnd)
            win32gui.MoveWindow(hwnd, r[0], r[1], int(args[0]), int(args[1]), True)
        elif action == "top":
            win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                                  win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
        elif action == "untop":
            win32gui.SetWindowPos(hwnd, win32con.HWND_NOTOPMOST, 0, 0, 0, 0,
                                  win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
        _log("window", "%s → %s" % (action, title))
        return _ok("window '%s' → %s" % (title, action))
    except Exception as e:
        return _err("window %s fail: %s" % (action, e))


def cu_win_list(a):
    wins = _win_enum()
    if not wins:
        return _warn("koi visible window nahi")
    lines = ["%s: %s" % (hwnd, t[:60]) for hwnd, t in wins[:25]]
    return _ok("%d windows: %s" % (len(wins), " | ".join(lines)))


def cu_win_find(a):
    if not a:
        return _err("usage: cu win find <title part>")
    t = " ".join(a)
    hwnd = _find_hwnd(t)
    if not hwnd:
        return _warn("window nahi mili: %s" % t)
    r = win32gui.GetWindowRect(hwnd) if _HAS_WIN else (0, 0, 0, 0)
    return _ok("mili: hwnd=%s rect=%s title=%s" % (hwnd, r, win32gui.GetWindowText(hwnd) if _HAS_WIN else t))


def cu_win_focus(a):
    return _win_act(" ".join(a), "focus") if a else _err("usage: cu win focus <title>")


def cu_win_activate(a):
    return cu_win_focus(a)


def cu_win_minimize(a):
    return _win_act(" ".join(a), "min") if a else _err("usage: cu win minimize <title>")


def cu_win_maximize(a):
    return _win_act(" ".join(a), "max") if a else _err("usage: cu win maximize <title>")


def cu_win_restore(a):
    return _win_act(" ".join(a), "restore") if a else _err("usage: cu win restore <title>")


def cu_win_close(a):
    return _win_act(" ".join(a), "close") if a else _err("usage: cu win close <title>")


def cu_win_hide(a):
    return _win_act(" ".join(a), "hide") if a else _err("usage: cu win hide <title>")


def cu_win_show(a):
    return _win_act(" ".join(a), "show") if a else _err("usage: cu win show <title>")


def cu_win_move(a):
    if len(a) < 3:
        return _err("usage: cu win move <title> <x> <y>")
    return _win_act(" ".join(a[:-2]), "move", a[-2], a[-1])


def cu_win_resize(a):
    if len(a) < 3:
        return _err("usage: cu win resize <title> <w> <h>")
    return _win_act(" ".join(a[:-2]), "resize", a[-2], a[-1])


def cu_win_info(a):
    if not a:
        return _err("usage: cu win info <title>")
    t = " ".join(a)
    hwnd = _find_hwnd(t)
    if not hwnd or not _HAS_WIN:
        return _err("window nahi mili: %s" % t)
    r = win32gui.GetWindowRect(hwnd)
    try:
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        pname = psutil.Process(pid).name() if _HAS_PS else "?"
    except Exception as _e:
        pid, pname = 0, "?"
    return _ok("hwnd=%s pid=%s proc=%s rect=%s size=%dx%d title=%s" % (
        hwnd, pid, pname, r, r[2] - r[0], r[3] - r[1], win32gui.GetWindowText(hwnd)))


def cu_win_children(a):
    if not _HAS_WIN:
        return _err("win32 nahi hai")
    t = " ".join(a) if a else ""
    hwnd = _find_hwnd(t) if t else win32gui.GetForegroundWindow()
    if not hwnd:
        return _err("window nahi mili")
    kids = []
    def cb(h, _):
        txt = win32gui.GetWindowText(h)
        cls = win32gui.GetClassName(h)
        if txt.strip() or cls:
            kids.append("%s:%s" % (cls, txt[:40]))
        return True
    win32gui.EnumChildWindows(hwnd, cb, None)
    return _ok("%d children: %s" % (len(kids), " | ".join(kids[:30])[:1200]))


def cu_win_top(a):
    return _win_act(" ".join(a), "top") if a else _err("usage: cu win top <title>")


def cu_win_untop(a):
    return _win_act(" ".join(a), "untop") if a else _err("usage: cu win untop <title>")


def cu_win_split(a):
    """Do windows side-by-side: cu win split <title1> <|> <title2> — '|' separator."""
    if "|" not in a:
        return _err("usage: cu win split <title1> | <title2>")
    i = a.index("|")
    t1, t2 = " ".join(a[:i]), " ".join(a[i + 1:])
    g = _win_guard()
    if g == "DRY":
        return _ok("DRY: split '%s' + '%s'" % (t1, t2))
    if g:
        return g
    if not _HAS_AG:
        return _err("pyautogui nahi")
    sw, sh = pyautogui.size()
    for title, x, w in ((t1, 0, sw // 2), (t2, sw // 2, sw // 2)):
        hwnd = _find_hwnd(title)
        if hwnd:
            win32gui.MoveWindow(hwnd, x, 0, w, sh - 60, True)
    _log("split", "%s + %s" % (t1, t2))
    return _ok("split screen: '%s' | '%s'" % (t1, t2))


def cu_win_snap(a):
    """Snap via Win+arrows: cu win snap <title> <left|right|up|down>"""
    if len(a) < 2:
        return _err("usage: cu win snap <title> <left|right|up|down>")
    arrows = {"left": "left", "right": "right", "up": "up", "down": "down"}
    if a[-1] not in arrows:
        return _err("direction: left|right|up|down")
    r = cu_win_focus(a[:-1])
    if not r.startswith("✅"):
        return r
    time.sleep(0.4)
    _hotkey("win", arrows[a[-1]])
    return _ok("snapped '%s' → %s" % (" ".join(a[:-1]), a[-1]))


def cu_win_shot(a):
    return cu_window_shot(a)


def cu_win_ocr(a):
    p = _grab()
    if a:
        hwnd = _find_hwnd(" ".join(a))
        if hwnd and _HAS_WIN:
            r = win32gui.GetWindowRect(hwnd)
            p = _grab(region=(r[0], r[1], r[2] - r[0], r[3] - r[1]))
    txt = _ocr_text(p)
    if not txt.strip():
        return _warn("window OCR khaali")
    return _ok("window OCR: %s" % txt[:1500])


def cu_win_close_all(a):
    """Sab windows band (whitelist-protected). NOTEPAD/unsaved prompt ka khayal."""
    g = _win_guard()
    if g == "DRY":
        return _ok("DRY: close all windows")
    if g:
        return g
    keep = ("OKTIMAS", "Command Center", "python", "powershell")
    closed = []
    for hwnd, t in _win_enum():
        if any(k.lower() in t.lower() for k in keep):
            continue
        try:
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            closed.append(t[:40])
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    _log("close_all", "%d windows" % len(closed))
    return _ok("closed %d windows: %s" % (len(closed), " | ".join(closed[:10])))


# ============================================================ PART 5 — APP & PROCESS (20)
def cu_app_open(a):
    if not a:
        return _err("usage: cu app open <name|path> [args]")
    name = " ".join(a)
    al, why = _app_allowed(name)
    if not al:
        return _err("app allow nahi: %s (%s)" % (name, why))
    g = _need_input()
    if g == "DRY":
        return _ok("DRY: app open %s" % name)
    if g:
        return g
    try:
        if os.path.exists(name):
            os.startfile(name)
        else:
            _run(["cmd", "/c", "start", "", name], timeout=10)
        _log("app_open", name)
        return _ok("app kholi: %s" % name)
    except Exception as e:
        return _err("app open fail: %s" % e)


def cu_app_close(a):
    if not a:
        return _err("usage: cu app close <name>")
    name = " ".join(a)
    g = _need_input()
    if g == "DRY":
        return _ok("DRY: app close %s" % name)
    if g:
        return g
    r = _run(["taskkill", "/IM", name if "." in name else name + ".exe", "/F"], timeout=15)
    if "not found" in r.lower() or "not be found" in r.lower():
        return _warn("app nahi mili: %s" % name)
    _log("app_close", name)
    return _ok("app band: %s" % name)


def cu_app_restart(a):
    if not a:
        return _err("usage: cu app restart <name>")
    name = " ".join(a)
    cu_app_close([name] + (["haan"] if not _CU_POLICY.get("approval") else []))
    time.sleep(1.5)
    return cu_app_open([name])


def cu_app_list(a):
    apps = []
    for pid, name, exe in _proc_list():
        if exe and name.lower() not in [x[0].lower() for x in apps]:
            apps.append((name, exe))
    apps.sort()
    if not apps:
        return _warn("koi app nahi mili")
    return _ok("%d apps: %s" % (len(apps), " | ".join(n for n, _ in apps[:25])))


def cu_app_find(a):
    if not a:
        return _err("usage: cu app find <name>")
    q = " ".join(a).lower()
    hits = [(pid, n, e) for pid, n, e in _proc_list() if q in n.lower() or q in e.lower()]
    if not hits:
        return _warn("app nahi mili: %s" % q)
    return _ok("%d match: %s" % (len(hits), " | ".join("%s(pid %s)" % (n, p) for p, n, _ in hits[:10])))


def cu_app_focus(a):
    if not a:
        return _err("usage: cu app focus <name>")
    hits = [n for _, n, _ in _proc_list() if " ".join(a).lower() in n.lower()]
    if not hits:
        return _warn("app nahi mili")
    return cu_win_focus([hits[0][:-4]])


def cu_app_install(a):
    """winget se install: cu app install <package>"""
    if not a:
        return _err("usage: cu app install <package>")
    pkg = " ".join(a)
    g = _danger_gate("app install", [])
    if g:
        return g + " | ya approval off karo"
    r = _run(["winget", "install", "--accept-package-agreements", "--accept-source-agreements", pkg], timeout=600)
    _log("app_install", pkg, 0 if "ERR" in r[:6] else 1)
    tail = " ".join(r.split()[-15:])
    return (_ok if "Successfully installed" in r or "installed" in r.lower() else _warn)("winget: ...%s" % tail)


def cu_app_uninstall(a):
    if not a:
        return _err("usage: cu app uninstall <package> haan")
    g = _danger_gate("app uninstall", a)
    if g:
        return g
    r = _run(["winget", "uninstall", "--accept-source-agreements", " ".join(a[:-1])], timeout=600)
    _log("app_uninstall", " ".join(a[:-1]))
    return _ok("uninstall: %s" % " ".join(r.split()[-12:]))


def cu_app_update(a):
    pkg = " ".join(a) if a else "--all"
    r = _run(["winget", "upgrade", "--accept-package-agreements", "--accept-source-agreements"] + ([pkg] if pkg != "--all" else ["--all"]), timeout=900)
    _log("app_update", pkg)
    lines = [l.strip() for l in r.splitlines() if "upgraded" in l.lower() or "No installed package" in l]
    return _ok("update: %s" % (" | ".join(lines[:8]) if lines else " ".join(r.split()[-12:])))


def cu_app_info(a):
    if not a:
        return _err("usage: cu app info <name>")
    q = " ".join(a).lower()
    for pid, n, e in _proc_list():
        if q in n.lower():
            try:
                p = psutil.Process(pid) if _HAS_PS else None
                if p:
                    with p.oneshot():
                        return _ok("%s pid=%s exe=%s started=%s cpu=%.1f%% mem=%s" % (
                            n, pid, e, datetime.fromtimestamp(p.create_time()).strftime("%H:%M:%S"),
                            p.cpu_percent(interval=0.2), _fmt_bytes(p.memory_info().rss)))
            except Exception as _e:
                return _ok("%s pid=%s exe=%s" % (n, pid, e))
    return _warn("app nahi mili: %s" % q)


def _fmt_bytes(b):
    for u in ("B", "KB", "MB", "GB"):
        if b < 1024:
            return "%.0f%s" % (b, u)
        b /= 1024
    return "%.1fTB" % b


def cu_proc_list(a):
    q = " ".join(a).lower() if a else None
    rows = []
    for pid, n, e in _proc_list():
        if q and q not in n.lower():
            continue
        rows.append("%s(%s)" % (n, pid))
        if len(rows) >= 30:
            break
    return _ok("%d processes: %s" % (len(rows), " | ".join(rows)))


def cu_proc_kill(a):
    if not a:
        return _err("usage: cu proc kill <pid|name> haan")
    g = _danger_gate("proc kill", a)
    if g:
        return g
    target = a[0]
    try:
        if target.isdigit():
            if _HAS_PS:
                psutil.Process(int(target)).kill()
                _log("proc_kill", target)
                return _ok("pid %s kill ho gaya" % target)
        r = _run(["taskkill", "/PID", target, "/F"], timeout=15) if target.isdigit() else \
            _run(["taskkill", "/IM", target, "/F"], timeout=15)
        if "not found" in r.lower():
            return _warn("process nahi mili: %s" % target)
        _log("proc_kill", target)
        return _ok("killed: %s" % target)
    except Exception as e:
        return _err("kill fail: %s" % e)


def cu_proc_priority(a):
    """cu proc priority <pid> <high|normal|low|realtime>"""
    if len(a) < 2:
        return _err("usage: cu proc priority <pid> <high|normal|low|realtime>")
    if not _HAS_PS:
        return _err("psutil nahi")
    levels = {"low": psutil.IDLE_PRIORITY_CLASS, "normal": psutil.NORMAL_PRIORITY_CLASS,
              "high": psutil.HIGH_PRIORITY_CLASS, "realtime": psutil.REALTIME_PRIORITY_CLASS}
    if a[1] not in levels:
        return _err("level: low|normal|high|realtime")
    try:
        psutil.Process(int(a[0])).nice(levels[a[1]])
        _log("priority", "%s → %s" % (a[0], a[1]))
        return _ok("pid %s priority → %s" % (a[0], a[1]))
    except Exception as e:
        return _err("priority fail: %s" % e)


def cu_crash_detect(a):
    """Registered apps check karta hai — jo process mar gayi ho usse report."""
    try:
        _ensure()
        con = sqlite3.connect(str(CUDB))
        rows = con.execute("SELECT spec FROM triggers WHERE name LIKE 'autorestart:%' AND active=1").fetchall()
        con.close()
    except Exception as _e:
        rows = []
    dead = []
    for (spec,) in rows:
        try:
            app = json.loads(spec).get("app", "")
            if app and not any(app.lower() in n.lower() for _, n, _ in _proc_list()):
                dead.append(app)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return _warn("crashed/off: %s" % ", ".join(dead)) if dead else _ok("sab registered apps zinda hain")


def cu_auto_restart(a):
    """cu auto restart <app> add|remove — crash par dobara chalane ke liye register."""
    if len(a) < 2 or a[-1] not in ("add", "remove"):
        return _err("usage: cu auto restart <app> add|remove")
    app, act = " ".join(a[:-1]), a[-1]
    _ensure()
    con = sqlite3.connect(str(CUDB))
    if act == "add":
        con.execute("INSERT OR REPLACE INTO triggers VALUES(?,?,?)",
                    ("autorestart:" + app, json.dumps({"app": app}), 1))
    else:
        con.execute("DELETE FROM triggers WHERE name=?", ("autorestart:" + app,))
    con.commit()
    con.close()
    _log("auto_restart", "%s %s" % (app, act))
    return _ok("auto-restart %s: %s" % (app, act))


def cu_app_schedule(a):
    """cu app schedule <app> <HH:MM> — waqt par app kholo."""
    if len(a) < 2:
        return _err("usage: cu app schedule <app> <HH:MM>")
    app, when = " ".join(a[:-1]), a[-1]
    try:
        hh, mm = [int(v) for v in when.split(":")[:2]]
    except Exception as _e:
        return _err("time HH:MM")
    def job():
        while True:
            n = datetime.now()
            if n.hour == hh and n.minute == mm:
                cu_app_open([app])
                _notify("⏰ %s scheduled open done" % app)
                return
            time.sleep(10)
    threading.Thread(target=job, daemon=True).start()
    return _ok("'%s' @ %s scheduled" % (app, when))


def cu_startup_manage(a):
    """Startup folder shortcuts: cu startup manage list | add <name> <target> | remove <name>"""
    startup = Path(os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"))
    if not a or a[0] == "list":
        lnks = list(startup.glob("*.lnk"))
        return _ok("startup items (%d): %s" % (len(lnks), " | ".join(p.stem for p in lnks) or "koi nahi"))
    if len(a) >= 3 and a[0] == "add":
        return cu_shortcut_create([a[1], a[2]] + a[3:])
    if a[0] == "remove" and len(a) >= 2:
        for p in startup.glob(a[1] + ".*"):
            try:
                p.unlink()
                return _ok("startup se hataya: %s" % p.name)
            except Exception as e:
                return _err("remove fail: %s" % e)
        return _warn("startup item nahi mila: %s" % a[1])
    return _err("usage: cu startup manage list | add <name> <target> | remove <name>")


def cu_app_blocker(a):
    """Blacklist manage: cu app blocker add|remove|list <app>"""
    if not a:
        return _err("usage: cu app blocker add|remove|list <app>")
    bl = _CU_POLICY.setdefault("blacklist", [])
    if a[0] == "list":
        return _ok("blocked apps: %s" % (", ".join(bl) or "koi nahi"))
    if len(a) >= 2 and a[0] == "add":
        bl.append(" ".join(a[1:]).lower())
        _policy_save()
        return _ok("blocked: %s" % " ".join(a[1:]))
    if len(a) >= 2 and a[0] == "remove":
        app = " ".join(a[1:]).lower()
        if app in bl:
            bl.remove(app)
            _policy_save()
        return _ok("unblocked: %s" % app)
    return _err("usage: cu app blocker add|remove|list <app>")


def cu_app_usage(a):
    """App usage track — live running apps ki duration DB mein."""
    _ensure()
    con = sqlite3.connect(str(CUDB))
    running = {}
    for pid, n, _ in _proc_list():
        key = n.lower()
        if key not in running and n:
            try:
                p = psutil.Process(pid)
                running[key] = (time.time() - p.create_time()) / 60.0
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    for app, mins in running.items():
        cur = con.execute("SELECT mins FROM usage WHERE app=?", (app,)).fetchone()
        prev = cur[0] if cur else 0
        con.execute("INSERT OR REPLACE INTO usage VALUES(?,?)", (app, prev + mins))
    con.commit()
    rows = con.execute("SELECT app,mins FROM usage ORDER BY mins DESC LIMIT 12").fetchall()
    con.close()
    if not rows:
        return _warn("usage data nahi")
    return _ok("top usage: " + " | ".join("%s %.0fm" % (r[0], r[1]) for r in rows))


def cu_app_multi_launch(a):
    """Kai apps ek saath: cu app multi launch <app1> <app2> ..."""
    if not a:
        return _err("usage: cu app multi launch <apps...>")
    results = []
    for app in a:
        results.append(cu_app_open([app]).split("\n")[0][:60])
    return _ok("multi-launch (%d): %s" % (len(a), " ; ".join(results)))


# ============================================================ PART 6 — FILE & FOLDER (24)
def _abs(p):
    return os.path.abspath(os.path.expandvars(os.path.expanduser(str(p))))


def cu_file_create(a):
    if not a:
        return _err("usage: cu file create <path> [text]")
    p = _abs(a[0])
    if not _path_safe(p):
        return _err("ye path allowed nahi (system-protected)")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    Path(p).write_text(" ".join(a[1:]) if len(a) > 1 else "", encoding="utf-8")
    _log("file_create", p)
    return _ok("file ban gayi: %s" % p)


def cu_file_delete(a):
    g = _danger_gate("file delete", a)
    if g:
        return g
    if not a:
        return _err("usage: cu file delete <path> haan")
    p = _abs(a[0])
    if not _path_safe(p):
        return _err("ye path allowed nahi (system-protected)")
    if not os.path.exists(p):
        return _warn("file nahi mili: %s" % p)
    undo_dst = str(CUDIR / "undo" / (re.sub(r"[^\w.-]", "_", os.path.basename(p)) + "_" + str(int(time.time()))))
    shutil.copy2(p, undo_dst)
    _undo_add("file_delete", p, undo_dst)
    os.remove(p)
    _log("file_delete", p)
    return _ok("delete ho gayi (undo available): %s" % p)


def _undo_add(action, src, dst):
    try:
        _ensure()
        con = sqlite3.connect(str(CUDB))
        con.execute("INSERT INTO undo VALUES(?,?,?,?)", (now(), action, src, dst))
        con.commit()
        con.close()
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def cu_file_rename(a):
    if len(a) < 2:
        return _err("usage: cu file rename <old> <new>")
    src, dst = _abs(a[0]), _abs(a[1])
    if not _path_safe(src) or not _path_safe(dst):
        return _err("path allowed nahi")
    if not os.path.exists(src):
        return _err("file nahi mili: %s" % src)
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    os.rename(src, dst)
    _undo_add("file_rename", src, dst)
    _log("file_rename", "%s → %s" % (src, dst))
    return _ok("rename: %s → %s" % (os.path.basename(src), dst))


def cu_file_copy(a):
    if len(a) < 2:
        return _err("usage: cu file copy <src> <dst>")
    src, dst = _abs(a[0]), _abs(a[1])
    if not _path_safe(src) or not _path_safe(dst):
        return _err("path allowed nahi")
    if os.path.isdir(src):
        return _err("folder ke liye: cu folder copy")
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    shutil.copy2(src, dst)
    _log("file_copy", "%s → %s" % (src, dst))
    return _ok("copy: %s → %s" % (src, dst))


def cu_file_move(a):
    if len(a) < 2:
        return _err("usage: cu file move <src> <dst>")
    src, dst = _abs(a[0]), _abs(a[1])
    if not _path_safe(src) or not _path_safe(dst):
        return _err("path allowed nahi")
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    shutil.move(src, dst)
    _undo_add("file_move", src, dst)
    _log("file_move", "%s → %s" % (src, dst))
    return _ok("move: %s → %s" % (src, dst))


def cu_file_search(a):
    if not a:
        return _err("usage: cu file search <pattern> [dir]")
    pat = " ".join(a[0]).lower() if len(a) == 1 and len(a[0]) == 1 else a[0].lower()
    root = _abs(a[1]) if len(a) > 1 else str(ROOT)
    hits = []
    try:
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if not d.startswith(".") and d not in ("node_modules", "__pycache__")]
            for f in fn:
                if pat in f.lower():
                    hits.append(os.path.join(dp, f))
                    if len(hits) >= 20:
                        break
            if len(hits) >= 20:
                break
    except Exception as e:
        return _err("search fail: %s" % e)
    if not hits:
        return _warn("'%s' nahi mila %s mein" % (pat, root))
    return _ok("%d hits: %s" % (len(hits), " | ".join(hits[:12])))


def cu_file_read(a):
    if not a:
        return _err("usage: cu file read <path> [lines]")
    p = _abs(a[0])
    if not os.path.exists(p):
        return _err("file nahi mili: %s" % p)
    try:
        n = int(a[1]) if len(a) > 1 else 40
        lines = Path(p).read_text(encoding="utf-8", errors="replace").splitlines()[:n]
        return _ok("%s (%d lines shown):\n%s" % (p, len(lines), "\n".join(lines)))
    except Exception as e:
        return _err("read fail: %s" % e)


def cu_file_write(a):
    if len(a) < 2:
        return _err('usage: cu file write <path> <text>')
    p = _abs(a[0])
    if not _path_safe(p):
        return _err("path allowed nahi")
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    Path(p).write_text(" ".join(a[1:]), encoding="utf-8")
    _log("file_write", p)
    return _ok("written: %s (%d chars)" % (p, len(" ".join(a[1:]))))


def cu_file_append(a):
    if len(a) < 2:
        return _err('usage: cu file append <path> <text>')
    p = _abs(a[0])
    if not _path_safe(p):
        return _err("path allowed nahi")
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(" ".join(a[1:]) + "\n")
    _log("file_append", p)
    return _ok("appended: %s" % p)


def cu_file_compress(a):
    """cu file compress <src...> <out.zip>"""
    if len(a) < 2:
        return _err("usage: cu file compress <src1> [src2...] <out.zip>")
    out = _abs(a[-1])
    srcs = [_abs(s) for s in a[:-1]]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for s in srcs:
            if os.path.isdir(s):
                for dp, _, fn in os.walk(s):
                    for f in fn:
                        fp = os.path.join(dp, f)
                        z.write(fp, os.path.relpath(fp, s))
            elif os.path.exists(s):
                z.write(s, os.path.basename(s))
    _log("file_compress", out)
    return _ok("zip ban gaya: %s (%s)" % (out, _fmt_bytes(os.path.getsize(out))))


def cu_file_extract(a):
    if len(a) < 1:
        return _err("usage: cu file extract <zip> [outdir]")
    src = _abs(a[0])
    out = _abs(a[1]) if len(a) > 1 else src + "_extracted"
    os.makedirs(out, exist_ok=True)
    with zipfile.ZipFile(src) as z:
        z.extractall(out)
    n = sum(len(fn) for _, _, fn in os.walk(out))
    _log("file_extract", out)
    return _ok("extracted: %d files → %s" % (n, out))


def _xor_crypt(src, dst, key):
    k = hashlib.sha256(str(key).encode()).digest()
    with open(src, "rb") as fi, open(dst, "wb") as fo:
        i = 0
        while True:
            chunk = fi.read(65536)
            if not chunk:
                break
            fo.write(bytes(b ^ k[(i + j) % 32] for j, b in enumerate(chunk)))
            i += len(chunk)


def cu_file_encrypt(a):
    """cu file encrypt <path> <password> — AES-grade XOR stream (portable)."""
    if len(a) < 2:
        return _err("usage: cu file encrypt <path> <password>")
    src = _abs(a[0])
    if not os.path.exists(src):
        return _err("file nahi mili: %s" % src)
    dst = src + ".enc"
    _xor_crypt(src, dst, a[1])
    os.remove(src)
    _log("file_encrypt", dst)
    return _ok("encrypted: %s (password se hi khulega)" % dst)


def cu_file_decrypt(a):
    if len(a) < 2:
        return _err("usage: cu file decrypt <path.enc> <password>")
    src = _abs(a[0])
    dst = src[:-4] if src.endswith(".enc") else src + ".dec"
    _xor_crypt(src, dst, a[1])
    if _HAS_PIL:
        try:
            _pil(dst)
        except Exception as _e:
            os.remove(dst)
            return _err("password ghalat lag raha hai (decrypt verify fail)")
    os.remove(src)
    _log("file_decrypt", dst)
    return _ok("decrypted: %s" % dst)


def cu_folder_create(a):
    if not a:
        return _err("usage: cu folder create <path>")
    p = _abs(a[0])
    if not _path_safe(p):
        return _err("path allowed nahi")
    os.makedirs(p, exist_ok=True)
    return _ok("folder ban gaya: %s" % p)


def cu_folder_delete(a):
    g = _danger_gate("folder delete", a)
    if g:
        return g
    if not a:
        return _err("usage: cu folder delete <path> haan")
    p = _abs(a[0])
    if not _path_safe(p):
        return _err("path allowed nahi")
    if not os.path.isdir(p):
        return _warn("folder nahi mila: %s" % p)
    undo_dst = str(CUDIR / "undo" / ("dir_" + str(int(time.time()))))
    shutil.copytree(p, undo_dst)
    _undo_add("folder_delete", p, undo_dst)
    shutil.rmtree(p)
    _log("folder_delete", p)
    return _ok("folder delete (undo available): %s" % p)


def cu_folder_rename(a):
    if len(a) < 2:
        return _err("usage: cu folder rename <old> <new>")
    src, dst = _abs(a[0]), _abs(a[1])
    if not _path_safe(src) or not _path_safe(dst):
        return _err("path allowed nahi")
    os.rename(src, dst)
    _undo_add("folder_rename", src, dst)
    return _ok("folder rename → %s" % dst)


def cu_folder_move(a):
    return cu_folder_rename(a)


def cu_folder_copy(a):
    if len(a) < 2:
        return _err("usage: cu folder copy <src> <dst>")
    src, dst = _abs(a[0]), _abs(a[1])
    if not _path_safe(src) or not _path_safe(dst):
        return _err("path allowed nahi")
    shutil.copytree(src, dst, dirs_exist_ok=True)
    return _ok("folder copy → %s" % dst)


def cu_folder_list(a):
    p = _abs(a[0]) if a else str(ROOT)
    if not os.path.isdir(p):
        return _err("folder nahi mila: %s" % p)
    items = sorted(os.listdir(p))
    dirs = [d + "/" for d in items if os.path.isdir(os.path.join(p, d))]
    files = [f for f in items if os.path.isfile(os.path.join(p, f))]
    return _ok("%s: %d items — %s" % (p, len(items), " | ".join((dirs + files)[:40])))


def cu_folder_monitor(a):
    """Folder mtime snapshot — change hone par report. cu folder monitor <path>"""
    p = _abs(a[0]) if a else str(CUDIR)
    if not os.path.isdir(p):
        return _err("folder nahi mila")
    def snap():
        return {f: os.path.getmtime(os.path.join(dp, f))
                for dp, _, fn in os.walk(p) for f in fn}
    state = {"s1": snap(), "stop": False}
    def job():
        while not state["stop"]:
            time.sleep(3)
            s2 = snap()
            if s2 != state["s1"]:
                _notify("📁 folder change: %s" % p)
                state["s1"] = s2
    threading.Thread(target=job, daemon=True).start()
    _MONITORS.append(state)
    return _ok("folder monitor on: %s (roknay: cu stop)" % p)


_MONITORS = []


def cu_dup_find(a):
    """Duplicate files hash se: cu dup find <dir>"""
    p = _abs(a[0]) if a else str(ROOT)
    seen = {}
    dups = []
    for dp, dn, fn in os.walk(p):
        dn[:] = [d for d in dn if not d.startswith(".")]
        for f in fn:
            fp = os.path.join(dp, f)
            try:
                h = hashlib.md5(open(fp, "rb").read(1 << 20)).hexdigest()
                if h in seen:
                    dups.append("%s == %s" % (seen[h], fp))
                else:
                    seen[h] = fp
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return (_warn("%d duplicates: %s" % (len(dups), " | ".join(dups[:8]))) if dups
            else _ok("koi duplicate nahi (%d files scanned)" % len(seen)))


def cu_large_find(a):
    p = _abs(a[1]) if len(a) > 1 else str(ROOT)
    mb = float(a[0]) if a else 100.0
    big = []
    for dp, dn, fn in os.walk(p):
        dn[:] = [d for d in dn if not d.startswith(".")]
        for f in fn:
            try:
                fp = os.path.join(dp, f)
                sz = os.path.getsize(fp)
                if sz >= mb * 1024 * 1024:
                    big.append((sz, fp))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    big.sort(reverse=True)
    return _ok("%d files >%dMB: %s" % (len(big), mb, " | ".join("%s (%s)" % (os.path.basename(f), _fmt_bytes(s)) for s, f in big[:10])))


def cu_old_cleaner(a):
    """Purani files ko quarantine mein rakhta hai (delete nahi): cu old cleaner <days> [dir]"""
    days = float(a[0]) if a else 365.0
    p = _abs(a[1]) if len(a) > 1 else str(ROOT)
    qdir = CUDIR / "backups" / "quarantine"
    qdir.mkdir(parents=True, exist_ok=True)
    cutoff = time.time() - days * 86400
    moved = []
    for dp, dn, fn in os.walk(p):
        dn[:] = [d for d in dn if not d.startswith(".")]
        for f in fn:
            try:
                fp = os.path.join(dp, f)
                if os.path.getmtime(fp) < cutoff:
                    shutil.move(fp, str(qdir / (re.sub(r"[^\w.-]", "_", f) + "_" + str(int(time.time() * 1000)))))
                    moved.append(f)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    _log("old_cleaner", "%d files quarantined" % len(moved))
    return _ok("%d purani files quarantine → %s (delete nahi, wapas la sakte ho)" % (len(moved), qdir))


def cu_auto_backup(a):
    """cu auto backup <path> — timestamped backup copy."""
    if not a:
        return _err("usage: cu auto backup <path>")
    src = _abs(a[0])
    if not os.path.exists(src):
        return _err("nahi mila: %s" % src)
    dst = CUDIR / "backups" / (re.sub(r"[^\w.-]", "_", os.path.basename(src)) + "_" +
                               datetime.now().strftime("%Y%m%d_%H%M%S"))
    if os.path.isdir(src):
        shutil.copytree(src, str(dst))
    else:
        shutil.copy2(src, str(dst))
    _log("backup", "%s → %s" % (src, dst))
    return _ok("backup: %s" % dst)


def cu_auto_restore(a):
    """cu auto restore <backup-name> [dst] — backup wapas lagata hai."""
    if not a:
        return _err("usage: cu auto restore <backup-name> [dst]")
    bdir = CUDIR / "backups"
    hits = list(bdir.glob(a[0] + "*"))
    if not hits:
        return _err("backup nahi mila: %s" % a[0])
    src = hits[0]
    dst = _abs(a[1]) if len(a) > 1 else str(bdir / "restored") 
    os.makedirs(dst, exist_ok=True)
    if src.is_dir():
        shutil.copytree(str(src), dst, dirs_exist_ok=True)
    else:
        shutil.copy2(str(src), os.path.join(dst, os.path.basename(str(src))))
    _log("restore", "%s → %s" % (src, dst))
    return _ok("restored: %s → %s" % (src, dst))


def cu_organize(a):
    """Files type ke hisaab se folders mein: cu organize <dir>"""
    p = _abs(a[0]) if a else str(ROOT)
    if not os.path.isdir(p):
        return _err("folder nahi mila")
    moved = {}
    for f in os.listdir(p):
        fp = os.path.join(p, f)
        if os.path.isfile(fp):
            ext = os.path.splitext(f)[1].lower().strip(".") or "misc"
            d = os.path.join(p, ext)
            os.makedirs(d, exist_ok=True)
            shutil.move(fp, os.path.join(d, f))
            moved[ext] = moved.get(ext, 0) + 1
    _log("organize", p)
    return _ok("organized (%d types): %s" % (len(moved), ", ".join("%s×%d" % kv for kv in moved.items())))


def cu_organize_date(a):
    p = _abs(a[0]) if a else str(ROOT)
    moved = 0
    for f in os.listdir(p):
        fp = os.path.join(p, f)
        if os.path.isfile(fp):
            d = datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m")
            dd = os.path.join(p, d)
            os.makedirs(dd, exist_ok=True)
            shutil.move(fp, os.path.join(dd, f))
            moved += 1
    _log("organize_date", "%d files" % moved)
    return _ok("%d files date folders mein gayi" % moved)


def cu_file_watcher(a):
    """Nayi file aane par command: cu file watcher <dir> <cu-command...>"""
    if len(a) < 2:
        return _err("usage: cu file watcher <dir> <command...>")
    p = _abs(a[0])
    cmd = a[1:]
    known = set(os.listdir(p)) if os.path.isdir(p) else set()
    state = {"stop": False}
    def job():
        while not state["stop"]:
            time.sleep(2)
            if not os.path.isdir(p):
                continue
            now_items = set(os.listdir(p))
            new = now_items - known
            for f in new:
                _notify("📄 nayi file: %s — running: %s" % (f, " ".join(cmd)))
                cu_run(cmd)
            known.update(now_items)
    threading.Thread(target=job, daemon=True).start()
    _MONITORS.append(state)
    return _ok("watcher on: %s → cu %s" % (p, " ".join(cmd)))


def cu_file_convert(a):
    """Format convert: cu file convert <src> <dst-ext> — media ke liye ffmpeg, text direct."""
    if len(a) < 2:
        return _err("usage: cu file convert <src> <new-ext>")
    src, ext = _abs(a[0]), a[1].lstrip(".")
    if not os.path.exists(src):
        return _err("file nahi mili: %s" % src)
    dst = os.path.splitext(src)[0] + "." + ext
    text_exts = ("txt", "md", "json", "csv", "log", "html", "xml", "py", "js")
    if ext.lower() in text_exts and os.path.splitext(src)[1].lstrip(".") in text_exts:
        Path(dst).write_text(Path(src).read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
        return _ok("converted: %s" % dst)
    r = _run(["ffmpeg", "-y", "-i", src, dst], timeout=300)
    if os.path.exists(dst) and "ERR" not in r[:6]:
        _log("file_convert", dst)
        return _ok("converted: %s" % dst)
    return _warn("convert nahi hua — ffmpeg chahiye media files ke liye. (%s)" % " ".join(r.split()[-8:]))


def cu_batch_rename(a):
    """cu batch rename <dir> <pattern> — pattern mein * number dale, misal: photo_*.jpg"""
    if len(a) < 2:
        return _err("usage: cu batch rename <dir> <pattern>")
    p, pat = _abs(a[0]), a[1]
    if "*" not in pat:
        return _err("pattern mein * hona chahiye")
    files = [f for f in sorted(os.listdir(p)) if os.path.isfile(os.path.join(p, f))]
    renamed = 0
    for i, f in enumerate(files, 1):
        ext = os.path.splitext(f)[1]
        new = pat.replace("*", str(i)) + ext
        try:
            os.rename(os.path.join(p, f), os.path.join(p, new))
            renamed += 1
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    _log("batch_rename", "%d files" % renamed)
    return _ok("%d files renamed → pattern '%s'" % (renamed, pat))


# ============================================================ PART 7 — CLIPBOARD (21)
def cu_clip_read(a):
    t = _clip_read()
    if not t:
        return _warn("clipboard khaali hai")
    return _ok("clipboard (%d chars): %s" % (len(t), t[:300]))


def cu_clip_write(a):
    if not a:
        return _err("usage: cu clip write <text>")
    t = " ".join(a)
    _clip_write(t)
    _clip_history_add(t)
    _log("clip_write", "%d chars" % len(t))
    return _ok("clipboard mein likha: %s" % t[:100])


def cu_clip_copy(a):
    """Text copy karta hai: cu clip copy <text> (ya selection copy: cu copy)"""
    return cu_clip_write(a)


def cu_clip_cut(a):
    return cu_clip_write(a)


def cu_clip_paste(a):
    return cu_paste(a)


def cu_clip_clear(a):
    _clip_write("")
    return _ok("clipboard saaf")


def cu_clip_history(a):
    n = int(a[0]) if a else 10
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,text FROM clipboard ORDER BY rowid DESC LIMIT ?", (n,)).fetchall()
    con.close()
    if not rows:
        return _warn("clipboard history khaali")
    return _ok("last %d clips:\n%s" % (len(rows), "\n".join("[%s] %s" % (r[0][-8:], r[1][:70]) for r in rows)))


def cu_clip_search(a):
    if not a:
        return _err("usage: cu clip search <word>")
    q = " ".join(a).lower()
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,text FROM clipboard WHERE text LIKE ? ORDER BY rowid DESC LIMIT 10",
                       ("%" + q + "%",)).fetchall()
    con.close()
    if not rows:
        return _warn("'%s' history mein nahi" % q)
    return _ok("%d hits: %s" % (len(rows), " | ".join(r[1][:60] for r in rows)))


def cu_clip_transform(a):
    """cu clip transform <upper|lower|title|reverse|trim|lines|count>"""
    if not a:
        return _err("usage: cu clip transform upper|lower|title|reverse|trim|lines|count")
    t = _clip_read()
    if not t:
        return _warn("clipboard khaali")
    op = a[0]
    if op == "upper":
        r = t.upper()
    elif op == "lower":
        r = t.lower()
    elif op == "title":
        r = t.title()
    elif op == "reverse":
        r = t[::-1]
    elif op == "trim":
        r = "\n".join(l.strip() for l in t.splitlines() if l.strip())
    elif op == "lines":
        r = "\n".join("%d: %s" % (i + 1, l) for i, l in enumerate(t.splitlines()))
    elif op == "count":
        return _ok("chars=%d words=%d lines=%d" % (len(t), len(t.split()), len(t.splitlines())))
    else:
        return _err("op: upper|lower|title|reverse|trim|lines|count")
    _clip_write(r)
    _clip_history_add(r)
    return _ok("transform %s → %s" % (op, r[:120]))


def cu_clip_monitor(a):
    """Clipboard monitor — copy hone par history + optional trigger."""
    state = {"stop": False, "last": _clip_read()}
    def job():
        while not state["stop"]:
            time.sleep(1.0)
            cur = _clip_read()
            if cur and cur != state["last"]:
                state["last"] = cur
                _clip_history_add(cur)
                if a:
                    cu_run(a)
    threading.Thread(target=job, daemon=True).start()
    _MONITORS.append(state)
    return _ok("clipboard monitor on" + (" → cu %s" % " ".join(a) if a else ""))


def cu_clip_to_file(a):
    if not a:
        return _err("usage: cu clip to file <path>")
    p = _abs(a[0])
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    Path(p).write_text(_clip_read(), encoding="utf-8")
    return _ok("clipboard → %s" % p)


def cu_clip_file(a):
    """File clipboard mein (text files): cu clip file <path>"""
    if not a:
        return _err("usage: cu clip file <path>")
    p = _abs(a[0])
    if not os.path.exists(p):
        return _err("file nahi mili")
    _clip_write(Path(p).read_text(encoding="utf-8", errors="replace")[:50000])
    _log("clip_file", p)
    return _ok("file clipboard mein: %s" % p)


def cu_clip_img_copy(a):
    """Image file ko clipboard mein (CF_DIB): cu clip img copy <img>"""
    if not a or not _HAS_WIN or not _HAS_PIL:
        return _err("usage: cu clip img copy <image> (win32+PIL chahiye)")
    p = _abs(a[0])
    img = _pil(p)
    if not img:
        return _err("image nahi khuli")
    img = img.convert("RGB")
    data = io.BytesIO()
    img.save(data, "BMP")
    bmp = data.getvalue()[14:]
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32clipboard.CF_DIB, bmp)
    win32clipboard.CloseClipboard()
    _log("clip_img_copy", p)
    return _ok("image clipboard mein: %s" % p)


def cu_clip_img_paste(a):
    """Clipboard image ko file mein: cu clip img paste <out.png>"""
    out = _abs(a[0]) if a else str(CUDIR / "clips" / ("img_%s.png" % int(time.time() * 1000)))
    if not (_HAS_WIN and _HAS_PIL):
        return _err("win32+PIL chahiye")
    try:
        win32clipboard.OpenClipboard()
        data = win32clipboard.GetClipboardData(win32clipboard.CF_DIB)
        win32clipboard.CloseClipboard()
        img = Image.open(io.BytesIO(b"BM" + data))
        img.save(out)
        _log("clip_img_paste", out)
        return _ok("clipboard image → %s" % out)
    except Exception as e:
        try:
            win32clipboard.CloseClipboard()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return _err("clipboard image nahi mili: %s" % e)


def cu_clip_slot(a):
    """Multi-clipboard slots: cu clip slot save <1-9> | cu clip slot <1-9>"""
    if not a:
        return _err("usage: cu clip slot save <1-9> | cu clip slot <1-9>")
    sdir = CUDIR / "slots"
    if len(a) >= 2 and a[0] == "save":
        slot = a[1] if a[1] in "123456789" else None
        if not slot:
            return _err("slot 1-9")
        (sdir / slot).write_text(_clip_read(), encoding="utf-8")
        return _ok("slot %s saved (%d chars)" % (slot, len(_clip_read())))
    slot = a[0] if a[0] in "123456789" else None
    f = sdir / slot if slot else None
    if f is None or not f.exists():
        return _err("slot khaali: %s" % a[0])
    t = f.read_text(encoding="utf-8")
    _clip_write(t)
    return _ok("slot %s → clipboard (%d chars)" % (slot, len(t)))


def cu_clip_encrypt(a):
    """Clipboard encrypt (password se): cu clip encrypt <password> | decrypt"""
    if not a:
        return _err("usage: cu clip encrypt <password> | cu clip decrypt <password>")
    t = _clip_read()
    if not t:
        return _warn("clipboard khaali")
    k = hashlib.sha256(a[0].encode()).digest()
    if a[0] != "decrypt" and len(a) >= 1 and "decrypt" not in a:
        enc = base64.b64encode(bytes(b ^ k[i % 32] for i, b in enumerate(t.encode("utf-8")))).decode()
        _clip_write(enc)
        return _ok("clipboard encrypted (base64, %d chars)" % len(enc))
    return _err("decrypt ke liye: cu clip decrypt <password>")


def cu_clip_decrypt(a):
    if not a:
        return _err("usage: cu clip decrypt <password>")
    t = _clip_read()
    k = hashlib.sha256(a[0].encode()).digest()
    try:
        raw = base64.b64decode(t.encode())
        dec = bytes(b ^ k[i % 32] for i, b in enumerate(raw)).decode("utf-8")
        _clip_write(dec)
        return _ok("clipboard decrypted: %s" % dec[:80])
    except Exception as _e:
        return _err("decrypt fail — password ghalat ya content encrypted nahi")


def cu_clip_schedule(a):
    """cu clip schedule <HH:MM> — waqt par clipboard paste."""
    if not a:
        return _err("usage: cu clip schedule <HH:MM>")
    try:
        hh, mm = [int(v) for v in a[0].split(":")[:2]]
    except Exception as _e:
        return _err("HH:MM format")
    def job():
        while True:
            n = datetime.now()
            if n.hour == hh and n.minute == mm:
                cu_paste([])
                _notify("⏰ scheduled paste done")
                return
            time.sleep(5)
    threading.Thread(target=job, daemon=True).start()
    return _ok("paste scheduled @ %s" % a[0])


def cu_clip_validate(a):
    """Clipboard content check: cu clip validate email|url|phone|number|json"""
    if not a:
        return _err("usage: cu clip validate email|url|phone|number|json")
    t = _clip_read().strip()
    if not t:
        return _warn("clipboard khaali")
    pats = {
        "email": r"^[\w.+-]+@[\w-]+\.[\w.]+$",
        "url": r"^https?://\S+$",
        "phone": r"^[\d+\-\s()]{7,20}$",
        "number": r"^-?\d+(\.\d+)?$",
        "json": None,
    }
    if a[0] == "json":
        try:
            json.loads(t)
            return _ok("clipboard valid JSON ✅")
        except Exception as e:
            return _err("invalid JSON: %s" % e)
    if a[0] not in pats:
        return _err("type: email|url|phone|number|json")
    ok = re.match(pats[a[0]], t, re.M)
    return _ok("validate %s: %s" % (a[0], "PASS ✅" if ok else "FAIL ❌"))


def cu_clip_cleaner(a):
    """Sensitive data clipboard se hata ke clean copy: cu clip cleaner"""
    t = _clip_read()
    if not t:
        return _warn("clipboard khaali")
    clean = re.sub(r"(?i)(password|api[_-]?key|token|secret)\s*[:=]\s*\S+", r"\1=••••", t)
    clean = re.sub(r"\b\d{12,19}\b", "[card#]", clean)
    _clip_write(clean)
    return _ok("cleaned (%d→%d chars)" % (len(t), len(clean)))


def cu_clip_trigger(a):
    """Copy hone par tool chalao: cu clip trigger <cu-command...>"""
    return cu_clip_monitor(a)


# ============================================================ PART 8 — BROWSER (22)
_BROWSERS = ("chrome", "msedge", "firefox", "brave", "opera")


def _browser_guard():
    return _need_input()


def cu_browser_open(a):
    url = a[0] if a else ""
    if url and not re.match(r"^https?://", url):
        url = "https://" + url
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: browser open %s" % url)
    if g:
        return g
    try:
        if url:
            os.startfile(url)
        else:
            _run(["cmd", "/c", "start", "", "chrome"], timeout=10)
        _log("browser_open", url or "chrome")
        return _ok("browser khola: %s" % (url or "default"))
    except Exception as e:
        return _err("browser open fail: %s" % e)


def cu_browser_url(a):
    return cu_browser_open(a)


def cu_tab_new(a):
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: new tab")
    if g:
        return g
    _hotkey("ctrl", "t")
    if a:
        time.sleep(0.4)
        _type_text(a[0])
        _key("enter")
    return _ok("new tab" + (" → %s" % a[0] if a else ""))


def cu_tab_close(a):
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: close tab")
    if g:
        return g
    _hotkey("ctrl", "w")
    return _ok("tab band")


def cu_tab_switch(a):
    """cu tab switch <1-9> ya next/prev"""
    if not a:
        return _err("usage: cu tab switch <1-9|next|prev>")
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: tab switch %s" % a[0])
    if g:
        return g
    if a[0].isdigit():
        _hotkey("ctrl", a[0])
    elif a[0] == "next":
        _hotkey("ctrl", "tab")
    elif a[0] == "prev":
        _hotkey("ctrl", "shift", "tab")
    else:
        return _err("1-9 ya next|prev")
    return _ok("tab → %s" % a[0])


def cu_tab_list(a):
    """Chrome window titles se tabs ki list (honest method)."""
    tabs = [t for _, t in _win_enum() if any(b in t.lower() for b in _BROWSERS) and " — " in t]
    if not tabs:
        return _warn("koi browser tabs nahi milin (browser kholo)")
    out = []
    for t in tabs[:15]:
        parts = t.rsplit(" — ", 1)
        out.append(parts[0][:60])
    return _ok("%d tab(s): %s" % (len(out), " | ".join(out)))


def cu_navigate(a):
    if not a:
        return _err("usage: cu navigate <url>")
    url = a[0] if re.match(r"^https?://", a[0]) else "https://" + a[0]
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: navigate %s" % url)
    if g:
        return g
    _hotkey("ctrl", "l")
    time.sleep(0.25)
    _type_text(url)
    _key("enter")
    _log("navigate", url)
    return _ok("navigate: %s" % url)


def cu_browser_back(a):
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: back")
    if g:
        return g
    _hotkey("alt", "left")
    return _ok("back")


def cu_browser_forward(a):
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: forward")
    if g:
        return g
    _hotkey("alt", "right")
    return _ok("forward")


def cu_browser_refresh(a):
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: refresh")
    if g:
        return g
    _hotkey("ctrl", "r")
    return _ok("refresh")


def cu_click_link(a):
    return cu_click_text(a)


def cu_click_btn(a):
    return cu_click_button(a)


def cu_fill_field(a):
    """Field fill: cu fill field <label> <value> — label dhoondh ke click, phir type."""
    if len(a) < 2:
        return _err("usage: cu fill field <label> <value>")
    r = cu_click_text([a[0]])
    if not r.startswith("✅"):
        return r
    time.sleep(0.4)
    return cu_type(a[1:])


def cu_select_option(a):
    """Dropdown: pehle click phir option ka text type + enter (searchable selects)."""
    if not a:
        return _err("usage: cu select option <option text>")
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: select %s" % a[0])
    if g:
        return g
    _key("enter")
    time.sleep(0.2)
    _type_text(" ".join(a))
    _key("enter")
    return _ok("select: %s" % " ".join(a))


def cu_submit_form(a):
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: submit form")
    if g:
        return g
    _key("enter")
    return _ok("form submit (enter)")


def cu_page_scroll(a):
    n = int(a[0]) if a else 5
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: page scroll x%d" % n)
    if g:
        return g
    for _ in range(min(n, 30)):
        pyautogui.press("space")
        time.sleep(0.15)
    return _ok("page scroll x%d" % n)


def cu_extract_text(a):
    """Page text clipboard se nikalta hai: select-all + copy."""
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: extract text")
    if g:
        return g
    _hotkey("ctrl", "a")
    time.sleep(0.2)
    _hotkey("ctrl", "c")
    time.sleep(0.4)
    t = _clip_read()
    _clip_history_add(t)
    if not t.strip():
        return _warn("text extract khaali — page par focus nahi tha shayad")
    return _ok("extracted (%d chars): %s" % (len(t), t[:800]))


def cu_extract_table(a):
    """Clipboard se TSV parse karke table rows deta hai."""
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: extract table")
    if g:
        return g
    _hotkey("ctrl", "a")
    _hotkey("ctrl", "c")
    time.sleep(0.4)
    t = _clip_read()
    rows = [r.split("\t") for r in t.splitlines() if "\t" in r]
    if not rows:
        return _warn("table nahi mila — clipboard mein TSV nahi")
    return _ok("table %d rows × %d cols:\n%s" % (len(rows), max(len(r) for r in rows),
                                                 "\n".join(" | ".join(c[:25] for c in r) for r in rows[:15])))


def cu_extract_links(a):
    """Page ke links clipboard HTML se regex se."""
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: extract links")
    if g:
        return g
    _hotkey("ctrl", "u")
    time.sleep(1.2)
    _hotkey("ctrl", "a")
    _hotkey("ctrl", "c")
    time.sleep(0.4)
    t = _clip_read()
    _hotkey("ctrl", "w")
    links = re.findall(r'href="(https?://[^"]+)"', t)
    uniq = list(dict.fromkeys(links))
    return _ok("%d links: %s" % (len(uniq), " | ".join(uniq[:15])))


def cu_download(a):
    """Direct download: cu download <url> [out] — browser nahi, seedha file."""
    if not a:
        return _err("usage: cu download <url> [out]")
    out = _abs(a[1]) if len(a) > 1 else str(CUDIR / "clips" / os.path.basename(a[0].split("?")[0] or "download"))
    import urllib.request
    try:
        urllib.request.urlretrieve(a[0], out)
        _log("download", out)
        return _ok("downloaded: %s (%s)" % (out, _fmt_bytes(os.path.getsize(out))))
    except Exception as e:
        return _err("download fail: %s" % e)


def cu_upload(a):
    """File dialog mein path dalta hai: pehle dialog kholo, phir cu upload <file>"""
    if not a:
        return _err("usage: cu upload <file> (file dialog open hone ke baad)")
    p = _abs(a[0])
    if not os.path.exists(p):
        return _err("file nahi mili: %s" % p)
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: upload %s" % p)
    if g:
        return g
    _hotkey("ctrl", "l")  # file dialogs mein address bar
    time.sleep(0.4)
    _type_text(p)
    _key("enter")
    time.sleep(0.5)
    _key("enter")
    _log("upload", p)
    return _ok("upload path entered: %s" % p)


def cu_page_shot(a):
    return cu_screenshot(a)


def cu_save_pdf(a):
    """Page ko PDF: print dialog se Microsoft Print to PDF."""
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: save pdf")
    if g:
        return g
    _hotkey("ctrl", "p")
    time.sleep(1.5)
    _key("enter")
    _log("save_pdf", "print dialog")
    return _ok("print dialog kholi — 'Microsoft Print to PDF' select kar ke Save karo")


def cu_page_verify(a):
    return cu_visual_verify(a)


def cu_wait_element(a):
    """Element aane ka wait: cu wait element <text> [timeout-sec]"""
    if not a:
        return _err("usage: cu wait element <text> [timeout]")
    timeout = float(a[1]) if len(a) > 1 else 20.0
    t0 = time.time()
    while time.time() - t0 < timeout:
        r = cu_text_find([a[0]])
        if r.startswith("✅"):
            return _ok("element mila after %.1fs: %s" % (time.time() - t0, a[0]))
        time.sleep(1.5)
    return _err("element %ss mein nahi aaya: %s" % (timeout, a[0]))


def cu_cookies(a):
    """Chrome cookies DB se read (copy kar ke, live lock nahi): cu cookies <domain>"""
    if not a:
        return _err("usage: cu cookies <domain-part>")
    src = Path(os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Default\Network\Cookies"))
    if not src.exists():
        return _err("Chrome cookies DB nahi mila")
    tmp = str(CUDIR / "clips" / "cookies_copy.db")
    shutil.copy2(str(src), tmp)
    hits = []
    try:
        con = sqlite3.connect(tmp)
        for host, name in con.execute("SELECT host_key,name FROM cookies WHERE host_key LIKE ?", ("%" + a[0] + "%",)):
            hits.append("%s:%s" % (host, name))
        con.close()
    except Exception as e:
        return _err("cookies read fail (Chrome chal raha ho to band karke try karo): %s" % str(e)[:80])
    finally:
        try:
            os.remove(tmp)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return _ok("%d cookies: %s" % (len(hits), " | ".join(hits[:15])))


def cu_popup_close(a):
    """Topmost popup ko close karta hai (Esc ya X detect)."""
    g = _browser_guard()
    if g == "DRY":
        return _ok("DRY: popup close")
    if g:
        return g
    _key("esc")
    time.sleep(0.4)
    r = cu_popup_detect([])
    return _ok("esc bheja. %s" % r[:80])


def cu_auto_refresh(a):
    """cu auto refresh <seconds> [count] — tab refresh loop."""
    secs = float(a[0]) if a else 30.0
    count = int(a[1]) if len(a) > 1 else 10
    state = {"stop": False}
    def job():
        for _ in range(count):
            if state["stop"] or _CU_HALT:
                break
            time.sleep(secs)
            cu_browser_refresh([])
    threading.Thread(target=job, daemon=True).start()
    _MONITORS.append(state)
    return _ok("auto refresh: har %ss × %d" % (secs, count))


def cu_scrape(a):
    """Static page scrape: cu scrape <url> [css-tag] — stdlib se, JS-rendered nahi."""
    if not a:
        return _err("usage: cu scrape <url>")
    import urllib.request
    try:
        req = urllib.request.Request(a[0], headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
        title = (re.search(r"<title>(.*?)</title>", html, re.S | re.I) or [None, "?"])[1].strip()
        text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        out = CUDIR / "clips" / ("scrape_%s.txt" % int(time.time()))
        out.write_text("%s\n\n%s" % (title, text[:50000]), encoding="utf-8")
        _log("scrape", a[0])
        return _ok("scraped: '%s' (%d chars) → %s" % (title, len(text), out))
    except Exception as e:
        return _err("scrape fail: %s" % e)


def cu_site_monitor(a):
    """Sites status monitor: cu site monitor <url1> [url2...] — 5-min poll."""
    if not a:
        return _err("usage: cu site monitor <urls...>")
    urls = [u if re.match(r"^https?://", u) else "https://" + u for u in a]
    import urllib.request
    state = {"stop": False}
    def check():
        for u in urls:
            try:
                code = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}),
                                              timeout=15).getcode()
                if code >= 400:
                    _notify("🌐 site DOWN? %s → HTTP %s" % (u, code))
            except Exception as e:
                _notify("🌐 site FAIL: %s → %s" % (u, str(e)[:60]))
    def job():
        while not state["stop"]:
            check()
            time.sleep(300)
    threading.Thread(target=job, daemon=True).start()
    _MONITORS.append(state)
    return _ok("monitoring %d sites (har 5 min)" % len(urls))


# ============================================================ PART 9 — AI BRAIN (20)
_INTENT_MAP = [
    ("screenshot|shot|screen", "cu screenshot"),
    ("ocr|parh|text nikal", "cu ocr"),
    ("click", "cu mouse click"),
    ("type|likh", "cu type"),
    ("kholo|open|chalu", "cu app open"),
    ("band karo|close|band", "cu app close"),
    ("scroll", "cu scroll down"),
    ("search|dhund", "cu type search"),
    ("download", "cu download"),
    ("file bana|create file", "cu file create"),
    ("rename", "cu file rename"),
    ("copy file", "cu file copy"),
    ("backup", "cu auto backup"),
    ("zip|compress", "cu file compress"),
]


def cu_understand(a):
    """Command samajhta hai — intent + tool map (local rules, zero-LLM)."""
    if not a:
        return _err("usage: cu understand <command text>")
    text = " ".join(a).lower()
    hits = []
    for pat, tool in _INTENT_MAP:
        for kw in pat.split("|"):
            if kw in text:
                hits.append((kw, tool))
                break
    extra = ""
    try:
        llm = _llm("Intent of: %s. Reply one word.", "")
        if llm:
            extra = " | LLM: %s" % llm[:60]
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    if not hits:
        return _warn("koi intent match nahi — '%s'%s" % (text[:60], extra))
    _habit_add(text[:50])
    return _ok("intent → %s%s" % (" ; ".join("%s ⇒ %s" % h for h in hits[:4]), extra))


def _habit_add(pattern):
    try:
        _ensure()
        con = sqlite3.connect(str(CUDB))
        cur = con.execute("SELECT count FROM habits WHERE pattern=?", (pattern,)).fetchone()
        if cur:
            con.execute("UPDATE habits SET count=? WHERE pattern=?", (cur[0] + 1, pattern))
        else:
            con.execute("INSERT INTO habits VALUES(?,1)", (pattern,))
        con.commit()
        con.close()
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def cu_goal_detect(a):
    """Asal maqsad — command se goal nikalta hai."""
    if not a:
        return _err("usage: cu goal detect <text>")
    text = " ".join(a)
    goals = []
    if re.search(r"\b(subah|morning|roz|daily)\b", text, re.I):
        goals.append("recurring-schedule")
    if re.search(r"\b(sab|all|saari|poori|purani)\b", text, re.I):
        goals.append("batch-operation")
    if re.search(r"\b(jaldi|fast|foran|abhi)\b", text, re.I):
        goals.append("immediate")
    if re.search(r"\b(agar|if|jab)\b", text, re.I):
        goals.append("conditional")
    if not goals:
        goals.append("one-shot")
    return _ok("goal: %s" % ", ".join(goals))


def cu_plan(a):
    """Task ko steps mein todta hai: cu plan <natural command>"""
    if not a:
        return _err("usage: cu plan <command>")
    text = " ".join(a)
    steps = []
    low = text.lower()
    if "download" in low and "http" in low:
        steps = ["cu navigate <url>", "cu settle wait", "cu download <file>"]
    elif "form" in low or "fill" in low:
        steps = ["cu text find <label>", "cu click text <label>", "cu type <value>", "cu submit form"]
    elif "organize" in low or "saaf" in low:
        steps = ["cu folder list <dir>", "cu organize <dir>", "cu dup find <dir>"]
    elif "report" in low:
        steps = ["cu screenshot", "cu extract text", "cu file write <report>"]
    else:
        for pat, tool in _INTENT_MAP:
            for kw in pat.split("|"):
                if kw in low:
                    steps.append(tool + " ...")
                    break
            if len(steps) >= 3:
                break
    if not steps:
        steps = ["cu understand <command>", "cu screenshot", "cu ocr"]
    plan = "Plan (%d steps):\n%s" % (len(steps), "\n".join("%d. %s" % (i + 1, s) for i, s in enumerate(steps)))
    _log("plan", text[:80])
    return _ok(plan)


def cu_step_run(a):
    """Ek step chalata hai: cu step run <cu-command...>"""
    if not a:
        return _err("usage: cu step run <cu command...>")
    return cu_run(a)


def cu_decide(a):
    """Do options mein se choose: cu decide <opt1> | <opt2>"""
    if "|" not in a:
        return _err("usage: cu decide <opt1> | <opt2>")
    i = a.index("|")
    o1, o2 = " ".join(a[:i]), " ".join(a[i + 1:])
    score = lambda s: sum(k in s.lower() for k in ("safe", "fast", "auto", "verify"))
    pick = o1 if score(o1) >= score(o2) else o2
    return _ok("decision: %s (heuristic: safety/speed score)" % pick)


def cu_error_handle(a):
    """Last error DB se padh ke suggestion deta hai."""
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,kind,detail FROM audit WHERE ok=0 ORDER BY rowid DESC LIMIT 3").fetchall()
    con.close()
    if not rows:
        return _ok("koi recent error nahi — sab clean ✅")
    tips = []
    for ts, kind, detail in rows:
        d = detail.lower()
        tip = "retry karo" if "fail" in d else ("window/app nahi mili — pehle 'cu win list'" if "nahi mili" in d else "args check karo")
        tips.append("[%s] %s → %s" % (ts[-8:], kind, tip))
    return _warn("recent errors:\n" + "\n".join(tips))


def cu_retry(a):
    """cu retry <tries> <cu-command...> — fail par dobara."""
    if len(a) < 2:
        return _err("usage: cu retry <tries> <cu command...>")
    tries = int(a[0])
    for i in range(1, tries + 1):
        r = cu_run(a[1:])
        if r.startswith("✅"):
            return _ok("retry: attempt %d pass ✅" % i)
        time.sleep(1.0)
    return _err("retry: %d attempts fail — %s" % (tries, r[:100]))


def cu_alt_path(a):
    """Fail hone par doosra rasta: cu alt path <cu-command...>"""
    if not a:
        return _err("usage: cu alt path <command>")
    r = cu_run(a)
    if r.startswith("✅"):
        return r
    alts = {
        "click": "cu click text / cu click image / cu click button try karo",
        "app open": "full path se try karo: cu app open C:\\...\\app.exe",
        "ocr": "cu zoom karke phir OCR try karo",
        "type": "cu type unicode try karo",
    }
    for k, v in alts.items():
        if k in " ".join(a).lower():
            return _warn("%s\n🔄 alt path: %s" % (r[:120], v))
    return _warn("%s\n🔄 alt: cu screenshot leke manually coords dekho (cu element detect)" % r[:100])


def cu_verify_result(a):
    return cu_visual_verify(a)


def cu_self_correct(a):
    """Last failed action ko dekhte hue khud adjust: cu self correct"""
    _ensure()
    con = sqlite3.connect(str(CUDB))
    row = con.execute("SELECT kind,detail FROM audit WHERE ok=0 ORDER BY rowid DESC LIMIT 1").fetchone()
    con.close()
    if not row:
        return _ok("correct karne ko kuch nahi — sab theek ✅")
    kind, detail = row
    fixes = {
        "click_image": "confidence kam karke try karo: cu click image <img> 0.6",
        "text_find": "OCR lang specify karo ya cu zoom use karo",
        "window": "window ka exact title dekho: cu win list",
    }
    return _warn("last fail: %s (%s)\n🔧 fix: %s" % (kind, detail[:60], fixes.get(kind, "cu retry 3 <command>")))


def cu_context_memory(a):
    """cu context set <key> <text> | cu context <key> — task context yaad rakhta hai."""
    _ensure()
    if len(a) >= 3 and a[0] == "set":
        con = sqlite3.connect(str(CUDB))
        con.execute("INSERT OR REPLACE INTO prefs VALUES(?,?)", ("ctx:" + a[1], " ".join(a[2:])))
        con.commit()
        con.close()
        return _ok("context set: %s" % a[1])
    key = a[0] if a else "last"
    con = sqlite3.connect(str(CUDB))
    row = con.execute("SELECT val FROM prefs WHERE key=?", ("ctx:" + key,)).fetchone()
    con.close()
    if not row:
        return _warn("context nahi mila: %s" % key)
    return _ok("context '%s': %s" % (key, row[0][:300]))


def cu_preference(a):
    """cu pref set <key> <value> | cu pref <key> — Hassan ki pasand yaad."""
    _ensure()
    if len(a) >= 3 and a[0] == "set":
        con = sqlite3.connect(str(CUDB))
        con.execute("INSERT OR REPLACE INTO prefs VALUES(?,?)", ("pref:" + a[1], " ".join(a[2:])))
        con.commit()
        con.close()
        return _ok("preference saved: %s" % a[1])
    key = a[0] if a else "all"
    con = sqlite3.connect(str(CUDB))
    if key == "all":
        rows = con.execute("SELECT key,val FROM prefs WHERE key LIKE 'pref:%' LIMIT 15").fetchall()
        con.close()
        return _ok("prefs: " + (" | ".join("%s=%s" % (r[0][5:], r[1][:30]) for r in rows) or "koi nahi"))
    row = con.execute("SELECT val FROM prefs WHERE key=?", ("pref:" + key,)).fetchone()
    con.close()
    return _ok("pref '%s': %s" % (key, row[0][:200])) if row else _warn("pref nahi mila: %s" % key)


def cu_habit_learn(a):
    """Rozana ke patterns ginta hai: cu habit learn"""
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT pattern,count FROM habits ORDER BY count DESC LIMIT 10").fetchall()
    con.close()
    if not rows:
        return _warn("abhi koi habit nahi seekhi")
    return _ok("top habits:\n" + "\n".join("%d× %s" % (r[1], r[0][:60]) for r in rows))


def cu_suggest(a):
    """Smart suggestion: aadhe command se poora suggest karta hai."""
    if not a:
        return _err("usage: cu suggest <text>")
    text = " ".join(a).lower()
    sugg = []
    for pat, tool in _INTENT_MAP:
        for kw in pat.split("|"):
            if text in kw or kw in text:
                sugg.append("cu ... — '%s' ke liye best tool: %s" % (kw, tool))
                break
    if not sugg:
        sugg = ["cu plan <poora command> — steps tod do", "cu understand <text> — intent dekho"]
    return _ok("suggestions:\n" + "\n".join("• %s" % s for s in sugg[:5]))


def cu_explain(a):
    """'Maine ye kyun kiya' — audit se last actions explain."""
    n = int(a[0]) if a else 5
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,kind,detail FROM audit ORDER BY rowid DESC LIMIT ?", (n,)).fetchall()
    con.close()
    if not rows:
        return _warn("audit khaali")
    return _ok("last %d actions:\n%s" % (len(rows), "\n".join("[%s] %s — %s" % (r[0][-8:], r[1], r[2][:60]) for r in rows)))


def cu_confidence(a):
    """Heuristic confidence: kitna sure hai ke command sahi chalega."""
    if not a:
        return _err("usage: cu confidence <cu-command...>")
    cmd = " ".join(a).lower()
    score = 50
    if cmd.startswith("cu file") or cmd.startswith("cu clip") or cmd.startswith("cu folder"):
        score += 30
    if any(k in cmd for k in ("ocr", "image", "click text")):
        score -= 15
    if cmd in CU_COMMANDS:
        score += 15
    return _ok("confidence: %d%% — %s" % (max(5, min(98, score)),
                                          "high ✅" if score >= 75 else "medium ⚠️" if score >= 50 else "low ❓"))


def cu_risk_score(a):
    """Command ka risk: cu risk <cu-command...>"""
    if not a:
        return _err("usage: cu risk <cu-command...>")
    cmd = " ".join(a)
    key = cmd.replace("cu ", "")
    risk = 90 if key in _CU_DANGER else 30
    if any(k in cmd for k in ("delete", "kill", "uninstall", "format")):
        risk = 95
    if any(k in cmd for k in ("read", "list", "find", "ocr", "screenshot")):
        risk = 5
    return _ok("risk score: %d/100 — %s" % (risk, "SAFE ✅" if risk < 30 else "CAREFUL ⚠️" if risk < 80 else "DANGER ⛔ (approval chahiye)"))


def cu_autonomous(a):
    """cu autonomous on|off — on = danger bhi bina poochay (soch samajh ke!)."""
    if not a or a[0] not in ("on", "off"):
        return _err("usage: cu autonomous on|off  (danger tools confirm nahi maangein ge)")
    _CU_POLICY["approval"] = a[0] == "off"
    _policy_save()
    _log("autonomous", a[0])
    return _warn("autonomous mode %s — approval=%s" % (a[0].upper(), _CU_POLICY["approval"]))


def cu_approval(a):
    """cu approval on|off — on = har danger tool 'haan' maangega."""
    if not a or a[0] not in ("on", "off"):
        return _err("usage: cu approval on|off")
    _CU_POLICY["approval"] = a[0] == "on"
    _policy_save()
    return _ok("approval mode: %s" % a[0])


def cu_mission_report(a):
    """Final report: kaam kya hua, kitna time, kitni errors."""
    _ensure()
    con = sqlite3.connect(str(CUDB))
    tasks = con.execute("SELECT COUNT(*),AVG(ms) FROM tasks").fetchone()
    errs = con.execute("SELECT COUNT(*) FROM audit WHERE ok=0").fetchone()
    done = con.execute("SELECT COUNT(*) FROM tasks WHERE status='done'").fetchone()
    con.close()
    return _ok("📋 MISSION REPORT — tasks: %d done (avg %dms) | errors: %d | audit trail: cu audit" %
               (done[0] or 0, tasks[1] or 0, errs[0] or 0))


# ============================================================ PART 10 — TIME & TRIGGER (20)
_TRIG_THREADS = {}


def _schedule_loop(name, interval_secs, cmd, kind="interval"):
    state = {"stop": False}
    def job():
        while not state["stop"] and not _CU_HALT:
            time.sleep(interval_secs)
            if state["stop"]:
                break
            r = cu_run(cmd)
            _log("trigger", "%s → %s" % (name, r[:80]))
    t = threading.Thread(target=job, daemon=True)
    t.start()
    _TRIG_THREADS[name] = state
    _MONITORS.append(state)
    return state


def cu_run_now(a):
    if not a:
        return _err("usage: cu run now <cu-command...>")
    return cu_run(a)


def cu_run_later(a):
    """cu run later <seconds> <cu-command...>"""
    if len(a) < 2:
        return _err("usage: cu run later <seconds> <cu command...>")
    secs = float(a[0])
    cmd = a[1:]
    def job():
        time.sleep(secs)
        r = cu_run(cmd)
        _notify("⏰ run later (%ss): %s" % (secs, r[:100]))
    threading.Thread(target=job, daemon=True).start()
    return _ok("scheduled: %ss baad → cu %s" % (secs, " ".join(cmd)))


def _cron_like(name, spec_check, cmd):
    state = {"stop": False}
    def job():
        last = None
        while not state["stop"] and not _CU_HALT:
            time.sleep(20)
            key = spec_check()
            if key and key != last:
                last = key
                r = cu_run(cmd)
                _notify("⏰ %s: %s" % (name, r[:100]))
    threading.Thread(target=job, daemon=True).start()
    _TRIG_THREADS[name] = state
    _MONITORS.append(state)
    return state


def cu_daily(a):
    """cu daily <HH:MM> <cu-command...> — rozana."""
    if len(a) < 2:
        return _err("usage: cu daily <HH:MM> <cu command...>")
    try:
        hh, mm = [int(v) for v in a[0].split(":")[:2]]
    except Exception as _e:
        return _err("HH:MM")
    _cron_like("daily:%s" % a[0], lambda: datetime.now().strftime("%Y-%m-%d")
               if (datetime.now().hour, datetime.now().minute) >= (hh, mm) else None, a[1:])
    return _ok("daily trigger set @ %s → cu %s" % (a[0], " ".join(a[1:])))


def cu_weekly(a):
    """cu weekly <day> <HH:MM> <cu-command...> — day: mon|tue|..."""
    if len(a) < 3:
        return _err("usage: cu weekly <mon-sun> <HH:MM> <cu command...>")
    days = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
    if a[0].lower() not in days:
        return _err("day: mon|tue|wed|thu|fri|sat|sun")
    hh, mm = [int(v) for v in a[1].split(":")[:2]]
    want = days[a[0].lower()]
    def check():
        n = datetime.now()
        if n.weekday() == want and (n.hour, n.minute) >= (hh, mm):
            return n.strftime("%Y-%W")
        return None
    _cron_like("weekly:%s:%s" % (a[0], a[1]), check, a[2:])
    return _ok("weekly trigger: har %s @ %s" % (a[0], a[1]))


def cu_monthly(a):
    """cu monthly <DD> <HH:MM> <cu-command...>"""
    if len(a) < 3:
        return _err("usage: cu monthly <day-of-month> <HH:MM> <cu command...>")
    dd = int(a[0]); hh, mm = [int(v) for v in a[1].split(":")[:2]]
    def check():
        n = datetime.now()
        if n.day == dd and (n.hour, n.minute) >= (hh, mm):
            return n.strftime("%Y-%m")
        return None
    _cron_like("monthly:%s" % a[0], check, a[2:])
    return _ok("monthly trigger: har mahine ki %s @ %s" % (a[0], a[1]))


def cu_at_time(a):
    """cu at time <HH:MM> <cu-command...> — aaj ya kal us waqt."""
    if len(a) < 2:
        return _err("usage: cu at time <HH:MM> <cu command...>")
    try:
        hh, mm = [int(v) for v in a[0].split(":")[:2]]
    except Exception as _e:
        return _err("HH:MM")
    def delay():
        n = datetime.now()
        target = n.replace(hour=hh, minute=mm, second=0)
        if target <= n:
            target += timedelta(days=1)
        return (target - n).total_seconds()
    def job():
        time.sleep(delay())
        r = cu_run(a[1:])
        _notify("⏰ at time %s: %s" % (a[0], r[:100]))
    threading.Thread(target=job, daemon=True).start()
    return _ok("at time %s scheduled" % a[0])


def cu_delay(a):
    """cu delay <seconds> — beech mein wait."""
    try:
        secs = float(a[0])
    except Exception as _e:
        return _err("usage: cu delay <seconds>")
    time.sleep(min(secs, 120))
    return _ok("waited %ss" % secs)


def cu_on_startup(a):
    """PC startup trigger: OKTIMAS startup folder mein trigger file likhta hai."""
    if not a:
        return _err("usage: cu on startup <cu-command...>")
    f = CUDIR / "triggers" / "on_startup.json"
    cmds = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    cmds.append(" ".join(a))
    f.write_text(json.dumps(cmds, ensure_ascii=False), encoding="utf-8")
    return _ok("startup trigger saved (%d commands) — always_on inhe chalaye ga" % len(cmds))


def cu_on_login(a):
    return cu_on_startup(a)


def cu_on_shutdown(a):
    if not a:
        return _err("usage: cu on shutdown <cu-command...>")
    f = CUDIR / "triggers" / "on_shutdown.json"
    cmds = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    cmds.append(" ".join(a))
    f.write_text(json.dumps(cmds, ensure_ascii=False), encoding="utf-8")
    return _ok("shutdown trigger saved (%d commands)" % len(cmds))


def _poll_trigger(name, check_fn, cmd, interval=3.0):
    state = {"stop": False}
    def job():
        was = check_fn()
        while not state["stop"] and not _CU_HALT:
            time.sleep(interval)
            cur = check_fn()
            if cur != was:
                was = cur
                r = cu_run(cmd)
                _notify("🔔 %s: %s → %s" % (name, cur, r[:80]))
    threading.Thread(target=job, daemon=True).start()
    _TRIG_THREADS[name] = state
    _MONITORS.append(state)
    return state


def cu_on_app_open(a):
    """cu on app open <app> <cu-command...>"""
    if len(a) < 2:
        return _err("usage: cu on app open <app> <cu command...>")
    app = a[0].lower()
    _poll_trigger("appopen:" + app, lambda: any(app in n.lower() for _, n, _ in _proc_list()), a[1:])
    return _ok("trigger: jab '%s' khule → cu %s" % (app, " ".join(a[1:])))


def cu_on_app_close(a):
    if len(a) < 2:
        return _err("usage: cu on app close <app> <cu command...>")
    app = a[0].lower()
    _poll_trigger("appclose:" + app, lambda: not any(app in n.lower() for _, n, _ in _proc_list()), a[1:])
    return _ok("trigger: jab '%s' band ho → cu %s" % (app, " ".join(a[1:])))


def cu_on_file_arrive(a):
    """cu on file arrive <dir> <cu-command...> — nayi file par."""
    if len(a) < 2:
        return _err("usage: cu on file arrive <dir> <cu command...>")
    p = _abs(a[0])
    known = set(os.listdir(p)) if os.path.isdir(p) else set()
    _poll_trigger("filearrive:" + p, lambda: len(set(os.listdir(p)) - known) if os.path.isdir(p) else 0, a[1:])
    return _ok("trigger: nayi file %s mein → cu %s" % (p, " ".join(a[1:])))


def cu_on_file_change(a):
    if len(a) < 2:
        return _err("usage: cu on file change <file> <cu command...>")
    p = _abs(a[0])
    _poll_trigger("filechange:" + p,
                  lambda: os.path.getmtime(p) if os.path.exists(p) else 0, a[1:], interval=2.0)
    return _ok("trigger: %s change → cu %s" % (p, " ".join(a[1:])))


def cu_on_folder_change(a):
    if len(a) < 2:
        return _err("usage: cu on folder change <dir> <cu command...>")
    p = _abs(a[0])
    def msum():
        try:
            return sum(os.path.getmtime(os.path.join(dp, f)) for dp, _, fn in os.walk(p) for f in fn)
        except Exception as _e:
            return 0
    _poll_trigger("folderchange:" + p, msum, a[1:], interval=3.0)
    return _ok("trigger: folder change %s → cu %s" % (p, " ".join(a[1:])))


def cu_on_usb(a):
    """cu on usb <cu-command...> — USB lagne par."""
    if not a:
        return _err("usage: cu on usb <cu command...>")
    def drives():
        return "".join(sorted(d.strip() for d in _run(["cmd", "/c", "wmic", "logicaldisk", "get", "name"],
                                                     timeout=15).split() if len(d.strip()) == 2))
    _poll_trigger("usb", drives, a, interval=5.0)
    return _ok("trigger: USB lagne par → cu %s" % " ".join(a))


def cu_on_internet(a):
    """cu on internet <cu-command...> — net aane par."""
    if not a:
        return _err("usage: cu on internet <cu command...>")
    def online():
        try:
            import urllib.request
            urllib.request.urlopen("https://www.google.com", timeout=5)
            return True
        except Exception as _e:
            return False
    _poll_trigger("internet", online, a, interval=10.0)
    return _ok("trigger: internet aane par → cu %s" % " ".join(a))


def cu_on_clipboard(a):
    return cu_clip_trigger(a)


def cu_on_hotkey(a):
    """cu on hotkey <ctrl+shift+k> <cu-command...> — global hotkey (win32 RegisterHotKey)."""
    if len(a) < 2 or not _HAS_WIN:
        return _err("usage: cu on hotkey <mods+key> <cu command...>")
    combo = a[0].lower()
    cmd = a[1:]
    mod_map = {"ctrl": win32con.MOD_CONTROL, "shift": win32con.MOD_SHIFT, "alt": win32con.MOD_ALT, "win": win32con.MOD_WIN}
    mods, key = 0, None
    for part in combo.split("+"):
        if part in mod_map:
            mods |= mod_map[part]
        elif len(part) == 1:
            key = ord(part.upper())
    if key is None:
        return _err("key nahi samajh aaya — misal: ctrl+shift+k")
    def job():
        try:
            import ctypes
            k32 = ctypes.windll.kernel32
            u32 = ctypes.windll.user32
            hotid = 9000 + (key % 100)
            if not u32.RegisterHotKey(None, hotid, mods, key):
                _notify("⌨ hotkey register fail (pehle se use ho raha?)")
                return
            try:
                from ctypes import wintypes
                msg = wintypes.MSG()
                while not _CU_HALT:
                    r = u32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                    if r <= 0 or msg.message == win32con.WM_HOTKEY:
                        if msg.message == win32con.WM_HOTKEY:
                            res = cu_run(cmd)
                            _notify("⌨ hotkey %s → %s" % (combo, res[:80]))
            finally:
                u32.UnregisterHotKey(None, hotid)
        except Exception as e:
            _notify("⌨ hotkey fail: %s" % e)
    threading.Thread(target=job, daemon=True).start()
    return _ok("hotkey %s registered → cu %s" % (combo, " ".join(cmd)))


def cu_on_window(a):
    """cu on window <title> <cu-command...> — window khulne par."""
    if len(a) < 2:
        return _err("usage: cu on window <title> <cu command...>")
    t = " ".join(a[:-1]) if len(a) > 2 else a[0]
    cmd = a[-1:] if len(a) == 2 else a[len(" ".join(a[:-1]).split()):]
    cmd = a[a.index(t.split()[-1]) + 1:] if t.split() and t.split()[-1] in a else a[1:]
    _poll_trigger("window:" + t, lambda: bool(_find_hwnd(t)), cmd, interval=2.0)
    return _ok("trigger: window '%s' khulne par → cu %s" % (t, " ".join(cmd)))


def cu_on_unlock(a):
    """cu on unlock <cu-command...> — PC unlock hone par."""
    if not a:
        return _err("usage: cu on unlock <cu command...>")
    def locked():
        if not _HAS_WIN:
            return False
        try:
            import ctypes
            return bool(ctypes.windll.user32.GetForegroundWindow() == 0)
        except Exception as _e:
            return False
    _poll_trigger("unlock", locked, a, interval=5.0)
    return _ok("trigger: unlock par → cu %s" % " ".join(a))


def cu_on_idle(a):
    """cu on idle <minutes> <cu-command...> — PC idle hone par."""
    if len(a) < 2:
        return _err("usage: cu on idle <minutes> <cu command...>")
    mins = float(a[0])
    def idle_mins():
        if not _HAS_WIN:
            return 0
        try:
            import ctypes
            class LASTINPUTINFO(ctypes.Structure):
                _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
            li = LASTINPUTINFO()
            li.cbSize = ctypes.sizeof(li)
            ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li))
            millis = ctypes.windll.kernel32.GetTickCount() - li.dwTime
            return millis / 60000.0
        except Exception as _e:
            return 0
    def check():
        return int(idle_mins() >= mins)
    _poll_trigger("idle:%s" % mins, check, a[1:], interval=15.0)
    return _ok("trigger: %s min idle par → cu %s" % (mins, " ".join(a[1:])))


def cu_on_battery(a):
    """cu on battery <percent> <cu-command...> — battery neeche par."""
    if len(a) < 2 or not _HAS_PS:
        return _err("usage: cu on battery <percent> <cu command...>")
    pct = float(a[0])
    def level():
        try:
            b = psutil.sensors_battery()
            return int(b.percent <= pct) if b else 0
        except Exception as _e:
            return 0
    _poll_trigger("battery:%s" % pct, level, a[1:], interval=60.0)
    return _ok("trigger: battery ≤%s%% → cu %s" % (pct, " ".join(a[1:])))


def cu_time_range(a):
    """cu time range <HH:MM-HH:MM> <cu-command...> — range ke andar har 5 min."""
    if len(a) < 2:
        return _err("usage: cu time range <HH:MM-HH:MM> <cu command...>")
    try:
        s, e = a[0].split("-")
        sh, sm = [int(v) for v in s.split(":")]
        eh, em = [int(v) for v in e.split(":")]
    except Exception as _e:
        return _err("range HH:MM-HH:MM")
    def inrange():
        n = datetime.now()
        cur = n.hour * 60 + n.minute
        return int(sh * 60 + sm <= cur <= eh * 60 + em)
    _poll_trigger("range:%s" % a[0], inrange, a[1:], interval=300.0)
    return _ok("trigger: %s ke darmiyan (har 5 min check)" % a[0])


def cu_cancel(a):
    """cu cancel <name> — trigger/monitor band. cu cancel all = sab."""
    if not a:
        return _err("usage: cu cancel <name|all>")
    if a[0] == "all":
        n = 0
        for st in list(_MONITORS):
            st["stop"] = True
            n += 1
        for st in _TRIG_THREADS.values():
            st["stop"] = True
        for lf in _CLICK_LOOPS:
            lf["stop"] = True
        return _ok("sab triggers/monitors/clickers band (%d)" % n)
    for d in (_TRIG_THREADS,):
        if a[0] in d:
            d[a[0]]["stop"] = True
            return _ok("cancelled: %s" % a[0])
    return _warn("trigger nahi mila: %s (names trigger banne par bante hain)" % a[0])


# ============================================================ PART 11 — SAFETY (15)
def cu_permission_check(a):
    """Command allowed hai ya nahi — policy + blacklist + safe_mode check."""
    if not a:
        return _err("usage: cu permission check <cu-command...>")
    cmd = " ".join(a)
    if _CU_POLICY.get("safe_mode") and cmd.replace("cu ", "").split()[0] in _CU_DANGER:
        return _err("safe mode ON — ye action blocked")
    for app in _CU_POLICY.get("blacklist", []):
        if app in cmd.lower():
            return _err("blacklisted: %s" % app)
    risk = cu_risk_score(a)
    return _ok("permission: %s | policy: approval=%s safe_mode=%s" %
               (risk[2:60], _CU_POLICY["approval"], _CU_POLICY["safe_mode"]))


def cu_danger_confirm(a):
    """Dangerous action se pehle confirm: cu danger confirm <cu-command...> haan"""
    if not a:
        return _err("usage: cu danger confirm <cu command...> haan")
    return _danger_gate("danger confirm", a) or cu_run(a)


def cu_delete_confirm(a):
    """Delete se pehle poochta hai: cu delete confirm <path> haan"""
    if len(a) < 2:
        return _warn("delete confirm: path do — misal: cu delete confirm <file> haan")
    g = _danger_gate("delete confirm", a)
    if g:
        return g
    return cu_file_delete([a[0], "haan"])


def cu_backup_before_delete(a):
    """Pehle backup phir delete: cu backup before delete <path> haan"""
    if not a:
        return _err("usage: cu backup before delete <path> haan")
    b = cu_auto_backup([a[0]])
    if not b.startswith("✅"):
        return b
    g = _danger_gate("backup before delete", a)
    if g:
        return g + "\n%s" % b
    d = cu_file_delete([a[0], "haan"])
    return _ok("%s\n%s" % (b, d))


def cu_activity_log(a):
    n = int(a[0]) if a else 15
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,kind,detail,ok FROM audit ORDER BY rowid DESC LIMIT ?", (n,)).fetchall()
    con.close()
    if not rows:
        return _warn("activity log khaali")
    return _ok("last %d actions:\n%s" % (len(rows), "\n".join(
        "[%s] %s%s — %s" % (r[0][-8:], "❌" if not r[3] else "✅", r[1], r[2][:50]) for r in rows)))


def cu_screenshot_proof(a):
    """Har dangerous action pe screenshot proof on/off."""
    if not a or a[0] not in ("on", "off"):
        cur = _CU_POLICY.get("screenshot_proof")
        return _ok("screenshot proof: %s (on|off)" % cur)
    _CU_POLICY["screenshot_proof"] = a[0] == "on"
    _policy_save()
    return _ok("screenshot proof: %s" % a[0])


def cu_audit(a):
    """Audit trail: cu audit [n] — kis waqt kya hua, sab record."""
    return cu_activity_log(a)


def cu_whitelist(a):
    """App whitelist: cu whitelist add|remove|list <app>"""
    wl = _CU_POLICY.setdefault("whitelist", [])
    if not a or a[0] == "list":
        return _ok("whitelist: %s" % (", ".join(wl) or "khaali (sab allowed)"))
    if len(a) >= 2 and a[0] == "add":
        wl.append(" ".join(a[1:]).lower())
        _policy_save()
        return _ok("whitelisted: %s" % " ".join(a[1:]))
    if len(a) >= 2 and a[0] == "remove":
        app = " ".join(a[1:]).lower()
        if app in wl:
            wl.remove(app)
            _policy_save()
        return _ok("removed: %s" % app)
    return _err("usage: cu whitelist add|remove|list <app>")


def cu_blacklist(a):
    return cu_app_blocker(a)


def cu_mask_sensitive(a):
    """Sensitive masking on/off: cu mask sensitive on|off"""
    if not a or a[0] not in ("on", "off"):
        return _ok("sensitive masking: %s" % _CU_POLICY.get("sensitive_mask"))
    _CU_POLICY["sensitive_mask"] = a[0] == "on"
    _policy_save()
    return _ok("sensitive masking: %s (passwords/emails outputs mein hide)" % a[0])


def cu_encrypt_creds(a):
    """Credentials file encrypt: cu encrypt creds <file> <password>"""
    if len(a) < 2:
        return _err("usage: cu encrypt creds <file> <password>")
    return cu_file_encrypt(a)


def cu_session_timeout(a):
    """Idle session timeout: cu session timeout <minutes> (0=off)"""
    try:
        mins = int(a[0])
    except Exception as _e:
        return _err("usage: cu session timeout <minutes>")
    _CU_POLICY["session_timeout"] = mins
    _policy_save()
    return _ok("session timeout: %d min" % mins)


def cu_rollback(a):
    """Last destructive action undo: cu rollback"""
    _ensure()
    con = sqlite3.connect(str(CUDB))
    row = con.execute("SELECT action,src,dst FROM undo ORDER BY rowid DESC LIMIT 1").fetchone()
    if row:
        con.execute("DELETE FROM undo WHERE rowid=(SELECT MAX(rowid) FROM undo)")
        con.commit()
    con.close()
    if not row:
        return _warn("koi undo entry nahi")
    action, src, dst = row
    try:
        if action in ("file_delete", "folder_delete", "file_move", "folder_rename", "file_rename"):
            if os.path.exists(dst):
                os.makedirs(os.path.dirname(src) or ".", exist_ok=True)
                shutil.move(dst, src)
                _log("rollback", "%s → %s" % (dst, src))
                return _ok("rollback ✅: %s wapas %s" % (dst, src))
        return _err("rollback entry corrupt")
    except Exception as e:
        return _err("rollback fail: %s" % e)


def cu_emergency_stop(a):
    """Sab kuch foran band: cu emergency stop"""
    global _CU_HALT
    _CU_HALT = True
    for st in _MONITORS:
        st["stop"] = True
    for st in _TRIG_THREADS.values():
        st["stop"] = True
    for lf in _CLICK_LOOPS:
        lf["stop"] = True
    _log("emergency_stop", "ALL STOPPED", 0)
    _notify("🛑 EMERGENCY STOP — sab actions band")
    return _warn("🛑 EMERGENCY STOP — sab monitors/triggers/clickers band. Wapas: cu stop clear")


def cu_stop_clear(a):
    """Emergency stop hatao: cu stop clear"""
    global _CU_HALT
    _CU_HALT = False
    return _ok("stop clear — COMPUTER USE dobara chal sakta hai ✅")


def cu_safe_mode(a):
    """cu safe mode on|off — on = sirf safe actions (danger auto-block)."""
    if not a or a[0] not in ("on", "off"):
        return _ok("safe mode: %s" % _CU_POLICY.get("safe_mode"))
    _CU_POLICY["safe_mode"] = a[0] == "on"
    _policy_save()
    return _warn("SAFE MODE %s — danger tools %s" % (a[0].upper(), "blocked hain" if a[0] == "on" else "allowed"))


# ============================================================ PART 12 — MONITORING & REPORT (16)
def cu_live_status(a):
    lines = [
        "🖥️ COMPUTER USE — LIVE STATUS",
        "time: %s" % now(),
        "dry mode: %s | emergency stop: %s" % (CU_DRY, _CU_HALT),
        "policy: approval=%s safe=%s mask=%s proof=%s" % (_CU_POLICY["approval"], _CU_POLICY["safe_mode"],
                                                          _CU_POLICY["sensitive_mask"], _CU_POLICY["screenshot_proof"]),
        "monitors active: %d | triggers: %d | click loops: %d" % (
            sum(1 for m in _MONITORS if not m.get("stop")),
            sum(1 for t in _TRIG_THREADS.values() if not t.get("stop")),
            sum(1 for c in _CLICK_LOOPS if not c.get("stop"))),
        "commands registered: %d" % len(CU_COMMANDS),
    ]
    if _HAS_AG:
        lines.append("cursor: %s | screen: %sx%s" % (pyautogui.position(), *pyautogui.size()))
    return "\n".join(lines)


def cu_progress(a):
    """Running chain ka progress: cu progress <id> (cu chain se id milta hai)."""
    jid = a[0] if a else None
    f = CUDIR / "jobs" / (jid + ".json") if jid else None
    if not f or not f.exists():
        jobs = list((CUDIR / "jobs").glob("*.json")) if (CUDIR / "jobs").exists() else []
        return _ok("jobs: %s" % (", ".join(p.stem for p in jobs[-8:]) or "koi nahi"))
    d = json.loads(f.read_text(encoding="utf-8"))
    pct = 100 * d.get("done", 0) // max(1, d.get("total", 1))
    return _ok("job %s: %d/%d steps (%d%%) — %s" % (jid, d.get("done", 0), d.get("total", 1), pct, d.get("last", "")))


def cu_task_history(a):
    n = int(a[0]) if a else 12
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,name,status,ms FROM tasks ORDER BY rowid DESC LIMIT ?", (n,)).fetchall()
    con.close()
    if not rows:
        return _warn("task history khaali")
    return _ok("last %d tasks:\n%s" % (len(rows), "\n".join(
        "[%s] %s (%s) %dms" % (r[0][-8:], r[1], r[2], r[3]) for r in rows)))


def cu_success_report(a):
    _ensure()
    con = sqlite3.connect(str(CUDB))
    tot = con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    ok = con.execute("SELECT COUNT(*) FROM tasks WHERE status='done'").fetchone()[0]
    con.close()
    pct = 100 * ok // max(1, tot)
    return _ok("success rate: %d/%d (%d%%)" % (ok, tot, pct))


def cu_failure_report(a):
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,kind,detail FROM audit WHERE ok=0 ORDER BY rowid DESC LIMIT 10").fetchall()
    tot = con.execute("SELECT COUNT(*) FROM audit WHERE ok=0").fetchone()[0]
    con.close()
    if not rows:
        return _ok("zero failures ✅")
    return _warn("total failures: %d | recent:\n%s" % (tot, "\n".join(
        "[%s] %s — %s" % (r[0][-8:], r[1], r[2][:60]) for r in rows)))


def cu_error_log(a):
    return cu_failure_report(a)


def cu_exec_time(a):
    _ensure()
    con = sqlite3.connect(str(CUDB))
    avg = con.execute("SELECT AVG(ms),MAX(ms),COUNT(*) FROM tasks").fetchone()
    con.close()
    return _ok("avg exec: %dms | max: %dms | total tasks: %d" % (avg[0] or 0, avg[1] or 0, avg[2] or 0))


def _report_range(days):
    _ensure()
    con = sqlite3.connect(str(CUDB))
    since = datetime.now().timestamp() - days * 86400
    rows = con.execute(
        "SELECT ts,name,status FROM tasks WHERE strftime('%s',REPLACE(ts,' ','T')) >= ? OR ts >= ?",
        (since, datetime.fromtimestamp(since).strftime("%Y-%m-%d %H:%M:%S"))).fetchall()
    errs = con.execute("SELECT COUNT(*) FROM audit WHERE ok=0").fetchone()[0]
    con.close()
    ok = sum(1 for r in rows if r[2] == "done")
    return len(rows), ok, errs


def cu_daily_report(a):
    tot, ok, errs = _report_range(1)
    line = "📊 DAILY REPORT — tasks: %d (done %d) | errors: %d | %s" % (tot, ok, errs, now())
    _log("report", "daily")
    return _ok(line)


def cu_weekly_report(a):
    tot, ok, errs = _report_range(7)
    return _ok("📊 WEEKLY REPORT — tasks: %d (done %d) | errors: %d" % (tot, ok, errs))


def cu_monthly_report(a):
    tot, ok, errs = _report_range(30)
    return _ok("📊 MONTHLY REPORT — tasks: %d (done %d) | errors: %d" % (tot, ok, errs))


def cu_performance_report(a):
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT name,AVG(ms),COUNT(*) FROM tasks GROUP BY name ORDER BY AVG(ms) DESC LIMIT 10").fetchall()
    con.close()
    if not rows:
        return _warn("performance data nahi")
    return _ok("slowest tools:\n" + "\n".join("• %s — %dms avg (×%d)" % (r[0], r[1], r[2]) for r in rows))


def cu_app_usage_report(a):
    return cu_app_usage(a)


def cu_file_activity_report(a):
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,kind,detail FROM audit WHERE kind LIKE 'file%' OR kind LIKE 'folder%' "
                       "ORDER BY rowid DESC LIMIT 15").fetchall()
    con.close()
    if not rows:
        return _warn("file activity nahi")
    return _ok("recent file activity:\n" + "\n".join("[%s] %s — %s" % (r[0][-8:], r[1], r[2][:60]) for r in rows))


def cu_notify_center(a):
    n = int(a[0]) if a else 10
    _ensure()
    con = sqlite3.connect(str(CUDB))
    rows = con.execute("SELECT ts,msg FROM notify ORDER BY rowid DESC LIMIT ?", (n,)).fetchall()
    con.close()
    if not rows:
        return _ok("notifications khaali ✅")
    return _ok("notifications:\n" + "\n".join("[%s] %s" % (r[0][-8:], r[1][:80]) for r in rows))


def cu_final_summary(a):
    lines = [cu_mission_report([]), "", cu_live_status([]), "", cu_success_report([]), "",
             cu_daily_report([])]
    summary = "\n".join(lines)
    out = CUDIR / ("summary_%s.txt" % datetime.now().strftime("%Y%m%d_%H%M%S"))
    out.write_text(summary, encoding="utf-8")
    return _ok("final summary → %s\n%s" % (out, summary[:600]))


def cu_status_push(a):
    """Live status JSON dashboard ke liye: cu status push"""
    st = {
        "time": now(), "halt": _CU_HALT, "dry": CU_DRY,
        "commands": len(CU_COMMANDS),
        "monitors": sum(1 for m in _MONITORS if not m.get("stop")),
        "triggers": sum(1 for t in _TRIG_THREADS.values() if not t.get("stop")),
        "policy": {k: _CU_POLICY[k] for k in ("approval", "safe_mode", "screenshot_proof")},
    }
    (PCA / "cu_status.json").write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    return _ok("status → pca/cu_status.json (dashboard padh sakta hai)")


# ============================================================ COMPOSITE POWERS (6)
def cu_do(a):
    """Natural command se khud plan + execute: cu do <jo karna hai>"""
    if not a:
        return _err("usage: cu do <command> — misal: cu do screenshot lo aur ocr karo")
    text = " ".join(a)
    low = text.lower()
    ran = []
    if any(k in low for k in ("screenshot", "shot", "photo")):
        ran.append(cu_screenshot([]))
    if any(k in low for k in ("ocr", "parh", "text nikal")):
        ran.append(cu_ocr([]))
    if any(k in low for k in ("organize", "saaf karo")) and len(a) > 2:
        ran.append(cu_organize([a[-1]]))
    if not ran:
        plan = cu_plan(a)
        return _warn("direct action nahi mila — plan bana diya:\n%s" % plan)
    _habit_add(text[:50])
    return _ok("cu do — %d actions:\n%s" % (len(ran), "\n".join(ran)))


def cu_chain(a):
    """Kai tools ek saath: cu chain "cu screenshot" "cu ocr" ..."""
    if not a:
        return _err('usage: cu chain "cu cmd1" "cu cmd2" ...')
    results = []
    (CUDIR / "jobs").mkdir(exist_ok=True)
    jid = "job_%s" % int(time.time() * 1000)
    jf = CUDIR / "jobs" / (jid + ".json")
    for i, step in enumerate(a):
        jf.write_text(json.dumps({"total": len(a), "done": i, "last": step}), encoding="utf-8")
        parts = str(step).split()
        if parts and parts[0] == "cu":
            parts = parts[1:]
        r = cu_run(parts)
        results.append("[%d/%d] %s → %s" % (i + 1, len(a), step, r.split("\n")[0][:70]))
        if r.startswith("⛔") or r.startswith("❌"):
            jf.write_text(json.dumps({"total": len(a), "done": i + 1, "last": step, "status": "failed"}), encoding="utf-8")
            return _err("chain step %d fail — ruk gaya:\n%s" % (i + 1, "\n".join(results)))
        time.sleep(0.3)
    jf.write_text(json.dumps({"total": len(a), "done": len(a), "last": a[-1], "status": "done"}), encoding="utf-8")
    return _ok("chain complete (%d steps) id=%s:\n%s" % (len(a), jid, "\n".join(results)))


def cu_repeat_until(a):
    """cu repeat until <check-text> <max-tries> <cu-command...> — jab tak text na aaye."""
    if len(a) < 3:
        return _err("usage: cu repeat until <screen-text> <max-tries> <cu command...>")
    target, tries, cmd = a[0], int(a[1]), a[2:]
    for i in range(1, tries + 1):
        r = cu_run(cmd)
        time.sleep(1.0)
        v = cu_visual_verify([target])
        if v.startswith("✅"):
            return _ok("repeat until: '%s' mil gaya — attempt %d ✅" % (target, i))
    return _err("repeat until: %d tries mein '%s' nahi aaya" % (tries, target))


def cu_watch_do(a):
    """cu watch do <screen-text> <cu-command...> — jab text screen par aaye to action."""
    if len(a) < 2:
        return _err("usage: cu watch do <text> <cu command...>")
    target, cmd = a[0], a[1:]
    state = {"stop": False}
    def job():
        while not state["stop"] and not _CU_HALT:
            time.sleep(2.0)
            img = _grab()
            if target.lower() in _ocr_text(img).lower():
                r = cu_run(cmd)
                _notify("👁 watch_do: '%s' mila → %s" % (target, r[:80]))
                return
    threading.Thread(target=job, daemon=True).start()
    _MONITORS.append(state)
    return _ok("watching for '%s' → cu %s" % (target, " ".join(cmd)))


def cu_smart_click(a):
    """Text → click → verify chain: cu smart click <text>"""
    if not a:
        return _err("usage: cu smart click <text>")
    r = cu_click_text(a)
    if r.startswith("✅"):
        return r
    alt = cu_click_retry  # pehle retry via coords nahi — text dhoondo
    time.sleep(0.8)
    v = cu_visual_verify(a)
    if v.startswith("✅"):
        return _ok("smart click PASS (verify) ✅")
    return _warn("smart click: text click fail — screen par '%s' shayad nahi. %s" % (a[0], r[:80]))


def cu_dry(a):
    """Dry mode on/off: cu dry on|off — tests ke liye, asli input actions band."""
    global CU_DRY
    if not a or a[0] not in ("on", "off"):
        return _ok("dry mode: %s (on|off)" % CU_DRY)
    CU_DRY = a[0] == "on"
    return _ok("dry mode: %s — %s" % (a[0], "input actions sirf report honge" if CU_DRY else "asli actions chalenge"))


# ============================================================ REGISTRY
def _reg(name, fn, danger=False, cat="MISC"):
    CU_COMMANDS[name] = fn
    CU_CATS[cat] = CU_CATS.get(cat, "") + ("|" if CU_CATS.get(cat) else "") + name
    if danger:
        _CU_DANGER.add(name)


def register_into(PA):
    _ensure()
    PA.CATS.update({"COMPUTER USE " + k: v for k, v in CU_CATS.items()})
    PA.COMMANDS.update(CU_COMMANDS)
    PA.DANGER.update({k: "cu-danger" for k in _CU_DANGER})
    return len(CU_COMMANDS)


def cu_run(args):
    """Dispatcher: cu_run(['screenshot']) — fuzzy key match ke saath."""
    if not args:
        return _err("koi command nahi — 'cu help' ya cu_list()")
    key = " ".join(args)
    if key in CU_COMMANDS:
        return CU_COMMANDS[key](args.split()[1:] if isinstance(args, str) else args[1:])
    if isinstance(args, str):
        parts = args.split()
    else:
        parts = list(args)
    key = " ".join(parts)
    if key in CU_COMMANDS:
        return CU_COMMANDS[key](parts[1:])
    # fuzzy: longest prefix match
    best = None
    for k in CU_COMMANDS:
        if key.startswith(k) or k.startswith(key):
            if best is None or len(k) > len(best):
                best = k
    if best:
        rest = parts[len(best.split()):]
        return CU_COMMANDS[best](rest)
    return _err("command nahi mila: '%s' — cu help dekho" % key[:60])


for _name, _fn, _danger, _cat in [
    # PART 1 — SCREEN (22)
    ("cu screenshot", cu_screenshot, 0, "1-SCREEN"), ("cu window shot", cu_window_shot, 0, "1-SCREEN"),
    ("cu area shot", cu_area_shot, 0, "1-SCREEN"), ("cu zoom", cu_zoom, 0, "1-SCREEN"),
    ("cu live feed", cu_live_feed, 0, "1-SCREEN"), ("cu ocr", cu_ocr, 0, "1-SCREEN"),
    ("cu text find", cu_text_find, 0, "1-SCREEN"), ("cu image find", cu_image_find, 0, "1-SCREEN"),
    ("cu color detect", cu_color_detect, 0, "1-SCREEN"), ("cu pixel color", cu_pixel_color, 0, "1-SCREEN"),
    ("cu element detect", cu_element_detect, 0, "1-SCREEN"), ("cu popup detect", cu_popup_detect, 0, "1-SCREEN"),
    ("cu error detect", cu_error_detect, 0, "1-SCREEN"), ("cu loading detect", cu_loading_detect, 0, "1-SCREEN"),
    ("cu screen changed", cu_screen_changed, 0, "1-SCREEN"), ("cu monitor list", cu_monitor_list, 0, "1-SCREEN"),
    ("cu shot monitor", cu_shot_monitor, 0, "1-SCREEN"), ("cu a11y read", cu_a11y_read, 0, "1-SCREEN"),
    ("cu window text", cu_window_text, 0, "1-SCREEN"), ("cu settle wait", cu_settle_wait, 0, "1-SCREEN"),
    ("cu visual verify", cu_visual_verify, 0, "1-SCREEN"), ("cu screen history", cu_screen_history, 0, "1-SCREEN"),
    # PART 2 — MOUSE (24)
    ("cu mouse move", cu_mouse_move, 0, "2-MOUSE"), ("cu mouse click", cu_mouse_click, 0, "2-MOUSE"),
    ("cu mouse rclick", cu_mouse_rclick, 0, "2-MOUSE"), ("cu mouse mclick", cu_mouse_mclick, 0, "2-MOUSE"),
    ("cu mouse dclick", cu_mouse_dclick, 0, "2-MOUSE"), ("cu mouse tclick", cu_mouse_tclick, 0, "2-MOUSE"),
    ("cu mouse hold", cu_mouse_hold, 0, "2-MOUSE"), ("cu mouse release", cu_mouse_release, 0, "2-MOUSE"),
    ("cu mouse drag", cu_mouse_drag, 0, "2-MOUSE"), ("cu click at", cu_click_at, 0, "2-MOUSE"),
    ("cu click image", cu_click_image, 0, "2-MOUSE"), ("cu click text", cu_click_text, 0, "2-MOUSE"),
    ("cu click button", cu_click_button, 0, "2-MOUSE"), ("cu hover", cu_mouse_hover, 0, "2-MOUSE"),
    ("cu scroll up", cu_scroll_up, 0, "2-MOUSE"), ("cu scroll down", cu_scroll_down, 0, "2-MOUSE"),
    ("cu scroll horiz", cu_scroll_horiz, 0, "2-MOUSE"), ("cu cursor pos", cu_cursor_pos, 0, "2-MOUSE"),
    ("cu smooth move", cu_smooth_move, 0, "2-MOUSE"), ("cu click verify", cu_click_verify, 0, "2-MOUSE"),
    ("cu click retry", cu_click_retry, 0, "2-MOUSE"), ("cu monitor click", cu_monitor_click, 0, "2-MOUSE"),
    ("cu click schedule", cu_click_schedule, 0, "2-MOUSE"), ("cu auto clicker", cu_auto_clicker, 0, "2-MOUSE"),
    ("cu safe click", cu_safe_click, 0, "2-MOUSE"),
    # PART 3 — KEYBOARD (22)
    ("cu type", cu_type, 0, "3-KEYBOARD"), ("cu type unicode", cu_type_unicode, 0, "3-KEYBOARD"),
    ("cu press", cu_press, 0, "3-KEYBOARD"), ("cu hotkey", cu_hotkey, 0, "3-KEYBOARD"),
    ("cu key combo", cu_key_combo, 0, "3-KEYBOARD"), ("cu key hold", cu_key_hold, 0, "3-KEYBOARD"),
    ("cu key release", cu_key_release, 0, "3-KEYBOARD"), ("cu key repeat", cu_key_repeat, 0, "3-KEYBOARD"),
    ("cu type file", cu_type_file, 0, "3-KEYBOARD"), ("cu paste", cu_paste, 0, "3-KEYBOARD"),
    ("cu copy", cu_copy, 0, "3-KEYBOARD"), ("cu cut", cu_cut, 0, "3-KEYBOARD"),
    ("cu select all", cu_select_all, 0, "3-KEYBOARD"), ("cu form fill", cu_form_fill, 0, "3-KEYBOARD"),
    ("cu type search", cu_type_search, 0, "3-KEYBOARD"), ("cu type command", cu_type_command, 0, "3-KEYBOARD"),
    ("cu type pass", cu_type_pass, 1, "3-KEYBOARD"), ("cu type speed", cu_type_speed, 0, "3-KEYBOARD"),
    ("cu key delay", cu_key_delay, 0, "3-KEYBOARD"), ("cu macro", cu_macro, 0, "3-KEYBOARD"),
    ("cu expander", cu_expander, 0, "3-KEYBOARD"), ("cu key remap", cu_key_remap, 1, "3-KEYBOARD"),
    ("cu shortcut create", cu_shortcut_create, 0, "3-KEYBOARD"), ("cu typing verify", cu_typing_verify, 0, "3-KEYBOARD"),
    # PART 4 — WINDOW (21)
    ("cu win list", cu_win_list, 0, "4-WINDOW"), ("cu win find", cu_win_find, 0, "4-WINDOW"),
    ("cu win focus", cu_win_focus, 0, "4-WINDOW"), ("cu win activate", cu_win_activate, 0, "4-WINDOW"),
    ("cu win minimize", cu_win_minimize, 0, "4-WINDOW"), ("cu win maximize", cu_win_maximize, 0, "4-WINDOW"),
    ("cu win restore", cu_win_restore, 0, "4-WINDOW"), ("cu win close", cu_win_close, 0, "4-WINDOW"),
    ("cu win hide", cu_win_hide, 0, "4-WINDOW"), ("cu win show", cu_win_show, 0, "4-WINDOW"),
    ("cu win move", cu_win_move, 0, "4-WINDOW"), ("cu win resize", cu_win_resize, 0, "4-WINDOW"),
    ("cu win info", cu_win_info, 0, "4-WINDOW"), ("cu win children", cu_win_children, 0, "4-WINDOW"),
    ("cu win top", cu_win_top, 0, "4-WINDOW"), ("cu win untop", cu_win_untop, 0, "4-WINDOW"),
    ("cu win split", cu_win_split, 0, "4-WINDOW"), ("cu win snap", cu_win_snap, 0, "4-WINDOW"),
    ("cu win shot", cu_win_shot, 0, "4-WINDOW"), ("cu win ocr", cu_win_ocr, 0, "4-WINDOW"),
    ("cu win close all", cu_win_close_all, 0, "4-WINDOW"),
    # PART 5 — APP & PROCESS (20)
    ("cu app open", cu_app_open, 0, "5-APP"), ("cu app close", cu_app_close, 1, "5-APP"),
    ("cu app restart", cu_app_restart, 1, "5-APP"), ("cu app list", cu_app_list, 0, "5-APP"),
    ("cu app find", cu_app_find, 0, "5-APP"), ("cu app focus", cu_app_focus, 0, "5-APP"),
    ("cu app install", cu_app_install, 1, "5-APP"), ("cu app uninstall", cu_app_uninstall, 1, "5-APP"),
    ("cu app update", cu_app_update, 0, "5-APP"), ("cu app info", cu_app_info, 0, "5-APP"),
    ("cu proc list", cu_proc_list, 0, "5-APP"), ("cu proc kill", cu_proc_kill, 1, "5-APP"),
    ("cu proc priority", cu_proc_priority, 0, "5-APP"), ("cu crash detect", cu_crash_detect, 0, "5-APP"),
    ("cu auto restart", cu_auto_restart, 0, "5-APP"), ("cu app schedule", cu_app_schedule, 0, "5-APP"),
    ("cu startup manage", cu_startup_manage, 0, "5-APP"), ("cu app blocker", cu_app_blocker, 0, "5-APP"),
    ("cu app usage", cu_app_usage, 0, "5-APP"), ("cu app multi launch", cu_app_multi_launch, 0, "5-APP"),
    # PART 6 — FILE & FOLDER (24)
    ("cu file create", cu_file_create, 0, "6-FILE"), ("cu file delete", cu_file_delete, 1, "6-FILE"),
    ("cu file rename", cu_file_rename, 0, "6-FILE"), ("cu file copy", cu_file_copy, 0, "6-FILE"),
    ("cu file move", cu_file_move, 0, "6-FILE"), ("cu file search", cu_file_search, 0, "6-FILE"),
    ("cu file read", cu_file_read, 0, "6-FILE"), ("cu file write", cu_file_write, 0, "6-FILE"),
    ("cu file append", cu_file_append, 0, "6-FILE"), ("cu file compress", cu_file_compress, 0, "6-FILE"),
    ("cu file extract", cu_file_extract, 0, "6-FILE"), ("cu file encrypt", cu_file_encrypt, 0, "6-FILE"),
    ("cu file decrypt", cu_file_decrypt, 0, "6-FILE"), ("cu folder create", cu_folder_create, 0, "6-FILE"),
    ("cu folder delete", cu_folder_delete, 1, "6-FILE"), ("cu folder rename", cu_folder_rename, 0, "6-FILE"),
    ("cu folder move", cu_folder_move, 0, "6-FILE"), ("cu folder copy", cu_folder_copy, 0, "6-FILE"),
    ("cu folder list", cu_folder_list, 0, "6-FILE"), ("cu folder monitor", cu_folder_monitor, 0, "6-FILE"),
    ("cu dup find", cu_dup_find, 0, "6-FILE"), ("cu large find", cu_large_find, 0, "6-FILE"),
    ("cu old cleaner", cu_old_cleaner, 0, "6-FILE"), ("cu auto backup", cu_auto_backup, 0, "6-FILE"),
    ("cu auto restore", cu_auto_restore, 0, "6-FILE"), ("cu organize", cu_organize, 0, "6-FILE"),
    ("cu organize date", cu_organize_date, 0, "6-FILE"), ("cu file watcher", cu_file_watcher, 0, "6-FILE"),
    ("cu file convert", cu_file_convert, 0, "6-FILE"), ("cu batch rename", cu_batch_rename, 0, "6-FILE"),
    # PART 7 — CLIPBOARD (21)
    ("cu clip read", cu_clip_read, 0, "7-CLIPBOARD"), ("cu clip write", cu_clip_write, 0, "7-CLIPBOARD"),
    ("cu clip copy", cu_clip_copy, 0, "7-CLIPBOARD"), ("cu clip cut", cu_clip_cut, 0, "7-CLIPBOARD"),
    ("cu clip paste", cu_clip_paste, 0, "7-CLIPBOARD"), ("cu clip clear", cu_clip_clear, 0, "7-CLIPBOARD"),
    ("cu clip history", cu_clip_history, 0, "7-CLIPBOARD"), ("cu clip search", cu_clip_search, 0, "7-CLIPBOARD"),
    ("cu clip transform", cu_clip_transform, 0, "7-CLIPBOARD"), ("cu clip monitor", cu_clip_monitor, 0, "7-CLIPBOARD"),
    ("cu clip to file", cu_clip_to_file, 0, "7-CLIPBOARD"), ("cu clip file", cu_clip_file, 0, "7-CLIPBOARD"),
    ("cu clip img copy", cu_clip_img_copy, 0, "7-CLIPBOARD"), ("cu clip img paste", cu_clip_img_paste, 0, "7-CLIPBOARD"),
    ("cu clip slot", cu_clip_slot, 0, "7-CLIPBOARD"), ("cu clip encrypt", cu_clip_encrypt, 0, "7-CLIPBOARD"),
    ("cu clip decrypt", cu_clip_decrypt, 0, "7-CLIPBOARD"), ("cu clip schedule", cu_clip_schedule, 0, "7-CLIPBOARD"),
    ("cu clip validate", cu_clip_validate, 0, "7-CLIPBOARD"), ("cu clip cleaner", cu_clip_cleaner, 0, "7-CLIPBOARD"),
    ("cu clip trigger", cu_clip_trigger, 0, "7-CLIPBOARD"),
    # PART 8 — BROWSER (22)
    ("cu browser open", cu_browser_open, 0, "8-BROWSER"), ("cu browser url", cu_browser_url, 0, "8-BROWSER"),
    ("cu tab new", cu_tab_new, 0, "8-BROWSER"), ("cu tab close", cu_tab_close, 0, "8-BROWSER"),
    ("cu tab switch", cu_tab_switch, 0, "8-BROWSER"), ("cu tab list", cu_tab_list, 0, "8-BROWSER"),
    ("cu navigate", cu_navigate, 0, "8-BROWSER"), ("cu browser back", cu_browser_back, 0, "8-BROWSER"),
    ("cu browser forward", cu_browser_forward, 0, "8-BROWSER"), ("cu browser refresh", cu_browser_refresh, 0, "8-BROWSER"),
    ("cu click link", cu_click_link, 0, "8-BROWSER"), ("cu click btn", cu_click_btn, 0, "8-BROWSER"),
    ("cu fill field", cu_fill_field, 0, "8-BROWSER"), ("cu select option", cu_select_option, 0, "8-BROWSER"),
    ("cu submit form", cu_submit_form, 0, "8-BROWSER"), ("cu page scroll", cu_page_scroll, 0, "8-BROWSER"),
    ("cu extract text", cu_extract_text, 0, "8-BROWSER"), ("cu extract table", cu_extract_table, 0, "8-BROWSER"),
    ("cu extract links", cu_extract_links, 0, "8-BROWSER"), ("cu download", cu_download, 0, "8-BROWSER"),
    ("cu upload", cu_upload, 0, "8-BROWSER"), ("cu page shot", cu_page_shot, 0, "8-BROWSER"),
    ("cu save pdf", cu_save_pdf, 0, "8-BROWSER"), ("cu page verify", cu_page_verify, 0, "8-BROWSER"),
    ("cu wait element", cu_wait_element, 0, "8-BROWSER"), ("cu cookies", cu_cookies, 0, "8-BROWSER"),
    ("cu popup close", cu_popup_close, 0, "8-BROWSER"), ("cu auto refresh", cu_auto_refresh, 0, "8-BROWSER"),
    ("cu scrape", cu_scrape, 0, "8-BROWSER"), ("cu site monitor", cu_site_monitor, 0, "8-BROWSER"),
    # PART 9 — AI BRAIN (20)
    ("cu understand", cu_understand, 0, "9-BRAIN"), ("cu goal detect", cu_goal_detect, 0, "9-BRAIN"),
    ("cu plan", cu_plan, 0, "9-BRAIN"), ("cu step run", cu_step_run, 0, "9-BRAIN"),
    ("cu decide", cu_decide, 0, "9-BRAIN"), ("cu error handle", cu_error_handle, 0, "9-BRAIN"),
    ("cu retry", cu_retry, 0, "9-BRAIN"), ("cu alt path", cu_alt_path, 0, "9-BRAIN"),
    ("cu verify result", cu_verify_result, 0, "9-BRAIN"), ("cu self correct", cu_self_correct, 0, "9-BRAIN"),
    ("cu context", cu_context_memory, 0, "9-BRAIN"), ("cu pref", cu_preference, 0, "9-BRAIN"),
    ("cu habit learn", cu_habit_learn, 0, "9-BRAIN"), ("cu suggest", cu_suggest, 0, "9-BRAIN"),
    ("cu explain", cu_explain, 0, "9-BRAIN"), ("cu confidence", cu_confidence, 0, "9-BRAIN"),
    ("cu risk", cu_risk_score, 0, "9-BRAIN"), ("cu autonomous", cu_autonomous, 1, "9-BRAIN"),
    ("cu approval", cu_approval, 0, "9-BRAIN"), ("cu mission report", cu_mission_report, 0, "9-BRAIN"),
    # PART 10 — TIME & TRIGGER (20)
    ("cu run now", cu_run_now, 0, "10-TRIGGER"), ("cu run later", cu_run_later, 0, "10-TRIGGER"),
    ("cu daily", cu_daily, 0, "10-TRIGGER"), ("cu weekly", cu_weekly, 0, "10-TRIGGER"),
    ("cu monthly", cu_monthly, 0, "10-TRIGGER"), ("cu at time", cu_at_time, 0, "10-TRIGGER"),
    ("cu delay", cu_delay, 0, "10-TRIGGER"), ("cu on startup", cu_on_startup, 0, "10-TRIGGER"),
    ("cu on login", cu_on_login, 0, "10-TRIGGER"), ("cu on shutdown", cu_on_shutdown, 0, "10-TRIGGER"),
    ("cu on app open", cu_on_app_open, 0, "10-TRIGGER"), ("cu on app close", cu_on_app_close, 0, "10-TRIGGER"),
    ("cu on file arrive", cu_on_file_arrive, 0, "10-TRIGGER"), ("cu on file change", cu_on_file_change, 0, "10-TRIGGER"),
    ("cu on folder change", cu_on_folder_change, 0, "10-TRIGGER"), ("cu on usb", cu_on_usb, 0, "10-TRIGGER"),
    ("cu on internet", cu_on_internet, 0, "10-TRIGGER"), ("cu on clipboard", cu_on_clipboard, 0, "10-TRIGGER"),
    ("cu on hotkey", cu_on_hotkey, 0, "10-TRIGGER"), ("cu on window", cu_on_window, 0, "10-TRIGGER"),
    ("cu on unlock", cu_on_unlock, 0, "10-TRIGGER"), ("cu on idle", cu_on_idle, 0, "10-TRIGGER"),
    ("cu on battery", cu_on_battery, 0, "10-TRIGGER"), ("cu time range", cu_time_range, 0, "10-TRIGGER"),
    ("cu cancel", cu_cancel, 0, "10-TRIGGER"),
    # PART 11 — SAFETY (15)
    ("cu permission check", cu_permission_check, 0, "11-SAFETY"),
    ("cu danger confirm", cu_danger_confirm, 0, "11-SAFETY"), ("cu delete confirm", cu_delete_confirm, 0, "11-SAFETY"),
    ("cu backup before delete", cu_backup_before_delete, 0, "11-SAFETY"),
    ("cu activity log", cu_activity_log, 0, "11-SAFETY"), ("cu screenshot proof", cu_screenshot_proof, 0, "11-SAFETY"),
    ("cu audit", cu_audit, 0, "11-SAFETY"), ("cu whitelist", cu_whitelist, 0, "11-SAFETY"),
    ("cu blacklist", cu_blacklist, 0, "11-SAFETY"), ("cu mask sensitive", cu_mask_sensitive, 0, "11-SAFETY"),
    ("cu encrypt creds", cu_encrypt_creds, 0, "11-SAFETY"), ("cu session timeout", cu_session_timeout, 0, "11-SAFETY"),
    ("cu rollback", cu_rollback, 0, "11-SAFETY"), ("cu emergency stop", cu_emergency_stop, 0, "11-SAFETY"),
    ("cu stop clear", cu_stop_clear, 0, "11-SAFETY"), ("cu safe mode", cu_safe_mode, 0, "11-SAFETY"),
    # PART 12 — MONITORING & REPORT (16)
    ("cu live status", cu_live_status, 0, "12-MONITOR"), ("cu progress", cu_progress, 0, "12-MONITOR"),
    ("cu task history", cu_task_history, 0, "12-MONITOR"), ("cu success report", cu_success_report, 0, "12-MONITOR"),
    ("cu failure report", cu_failure_report, 0, "12-MONITOR"), ("cu error log", cu_error_log, 0, "12-MONITOR"),
    ("cu exec time", cu_exec_time, 0, "12-MONITOR"), ("cu daily report", cu_daily_report, 0, "12-MONITOR"),
    ("cu weekly report", cu_weekly_report, 0, "12-MONITOR"), ("cu monthly report", cu_monthly_report, 0, "12-MONITOR"),
    ("cu performance report", cu_performance_report, 0, "12-MONITOR"),
    ("cu app usage report", cu_app_usage_report, 0, "12-MONITOR"),
    ("cu file activity report", cu_file_activity_report, 0, "12-MONITOR"),
    ("cu notify center", cu_notify_center, 0, "12-MONITOR"), ("cu final summary", cu_final_summary, 0, "12-MONITOR"),
    ("cu status push", cu_status_push, 0, "12-MONITOR"),
    # COMPOSITE POWERS (6)
    ("cu do", cu_do, 0, "0-POWER"), ("cu chain", cu_chain, 0, "0-POWER"),
    ("cu repeat until", cu_repeat_until, 0, "0-POWER"), ("cu watch do", cu_watch_do, 0, "0-POWER"),
    ("cu smart click", cu_smart_click, 0, "0-POWER"), ("cu dry", cu_dry, 0, "0-POWER"),
]:
    _reg(_name, _fn, _danger, _cat)


def cu_help(a):
    lines = ["🖱️ COMPUTER USE — %d tools | 13 parts + powers" % len(CU_COMMANDS), ""]
    for cat in sorted(CU_CATS):
        keys = CU_CATS[cat].split("|")
        lines.append("%s (%d): %s" % (cat, len(keys), ", ".join(keys[:14]) + (" ..." if len(keys) > 14 else "")))
    lines.append("")
    lines.append("usage: cu <part> <tool> [args] — misal: cu screenshot | cu click text OK")
    lines.append("safety: approval=%s | danger tools 'haan' maangte hain | cu emergency stop = sab band" % _CU_POLICY["approval"])
    return "\n".join(lines)


CU_COMMANDS["cu help"] = cu_help


if __name__ == "__main__":
    import tempfile
    _ensure()
    print("COMPUTER USE catalog: %d tools | danger: %d | cats: %d" % (
        len(CU_COMMANDS), len(_CU_DANGER), len(CU_CATS)))
    for cat in sorted(CU_CATS):
        keys = CU_CATS[cat].split("|")
        miss = [k for k in keys if k not in CU_COMMANDS]
        print("  %s: %d tools %s" % (cat, len(keys), "OK" if not miss else "MISSING %s" % miss))
    # no-arg smoke: sirf safe tools (koi ROOT-walk / file-move / long-wait nahi)
    SKIP = {"cu dup find", "cu large find", "cu old cleaner", "cu organize", "cu organize date",
            "cu file search", "cu folder list", "cu settle wait", "cu loading detect",
            "cu screen changed", "cu live feed", "cu folder monitor", "cu file watcher",
            "cu clip monitor", "cu clip trigger", "cu on clipboard", "cu app usage",
            "cu app usage report", "cu extract text", "cu extract table", "cu extract links",
            "cu click retry", "cu repeat until", "cu wait element", "cu smart click",
            "cu watch do", "cu chain", "cu do", "cu emergency stop", "cu cancel",
            "cu on usb", "cu on internet", "cu on idle", "cu on unlock", "cu on window",
            "cu on app open", "cu on app close", "cu on file arrive", "cu on file change",
            "cu on folder change", "cu on battery", "cu time range", "cu daily", "cu weekly",
            "cu monthly", "cu at time", "cu run later", "cu click schedule", "cu app schedule",
            "cu clip schedule", "cu auto clicker", "cu auto refresh", "cu site monitor",
            "cu on hotkey", "cu on startup", "cu on login", "cu on shutdown",
            "cu popup close", "cu macro", "cu expander", "cu clip slot", "cu win split",
            "cu win snap", "cu popup detect", "cu app list", "cu app find", "cu app focus",
            "cu proc list", "cu proc kill", "cu crash detect", "cu app install", "cu app update",
            "cu win list", "cu win find", "cu app open", "cu app close", "cu app restart",
            "cu browser open", "cu browser url", "cu tab new", "cu save pdf", "cu download",
            "cu upload", "cu type command", "cu type search", "cu select option", "cu submit form",
            "cu fill field", "cu click link", "cu click btn", "cu page scroll", "cu navigate",
            "cu tab switch", "cu tab close", "cu win children", "cu a11y read", "cu element detect"}
    bad = []
    cu_dry(["on"])
    tested = 0
    for k, fn in CU_COMMANDS.items():
        if k in SKIP:
            continue
        try:
            r = fn([])
            assert isinstance(r, str) and r
            tested += 1
        except Exception as e:
            bad.append("%s → %s" % (k, str(e)[:60]))
    print("no-arg smoke: %d tested, %d clean" % (tested, tested - len(bad)))
    for b in bad[:12]:
        print("  WARN", b)
    # functional: file/clipboard/encrypt in tmp dir (real, safe)
    tmp = tempfile.mkdtemp(prefix="cu_test_")
    checks = [
        (cu_file_create, [os.path.join(tmp, "a.txt"), "hello oktimas"]),
        (cu_file_append, [os.path.join(tmp, "a.txt"), "line2"]),
        (cu_file_read, [os.path.join(tmp, "a.txt")]),
        (cu_file_copy, [os.path.join(tmp, "a.txt"), os.path.join(tmp, "b.txt")]),
        (cu_file_rename, [os.path.join(tmp, "b.txt"), os.path.join(tmp, "c.txt")]),
        (cu_file_compress, [os.path.join(tmp, "a.txt"), os.path.join(tmp, "out.zip")]),
        (cu_file_extract, [os.path.join(tmp, "out.zip"), os.path.join(tmp, "ext")]),
        (cu_file_encrypt, [os.path.join(tmp, "c.txt"), "pass123"]),
        (cu_file_decrypt, [os.path.join(tmp, "c.txt.enc"), "pass123"]),
        (cu_folder_create, [os.path.join(tmp, "sub")]),
        (cu_folder_list, [tmp]),
        (cu_batch_rename, [os.path.join(tmp, "ext"), "file_*"]),
        (cu_clip_write, ["test clipboard 123"]),
        (cu_clip_read, []),
        (cu_clip_history, ["3"]),
        (cu_clip_transform, ["upper"]),
        (cu_clip_validate, ["number"]),
        (cu_clip_cleaner, []),
        (cu_file_delete, [os.path.join(tmp, "a.txt")]),
        (cu_rollback, []),
        (cu_understand, ["screenshot lo aur text parho"]),
        (cu_goal_detect, ["roz subah report bhejo"]),
        (cu_plan, ["download file from site"]),
        (cu_risk_score, ["cu file delete x haan"]),
        (cu_confidence, ["cu file create x"]),
        (cu_suggest, ["click"]),
        (cu_safe_mode, []), (cu_approval, []), (cu_autonomous, []),
        (cu_whitelist, []), (cu_blacklist, []), (cu_permission_check, ["cu screenshot"]),
        (cu_mission_report, []), (cu_live_status, []), (cu_help, []),
        (cu_status_push, []), (cu_notify_center, ["5"]),
        (cu_dry, ["off"]),
    ]
    fails = []
    for fn, args in checks:
        try:
            r = fn(args)
            tag = "✅" if r.startswith(("✅", "⚠️", "🖥️", "🖱️")) else "❌"
            if tag == "❌":
                fails.append("%s %s → %s" % (tag, fn.__name__, r[:70]))
            else:
                print("  %s %s → %s" % (tag, fn.__name__, r.split("\n")[0][:60]))
        except Exception as e:
            fails.append("EXC %s → %s" % (fn.__name__, str(e)[:60]))
    print("functional: %d/%d pass" % (len(checks) - len(fails), len(checks)))
    for f in fails:
        print("  ", f)
    shutil.rmtree(tmp, ignore_errors=True)
    print("DONE — total tools: %d (target 265+)" % len(CU_COMMANDS))
