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
OKTIMAS DESKTOP SHELL v6 — "ek hi badan"
========================================
Desktop app = WAHI web dashboard (localhost:8766). Koi alag UI nahi.
- Chrome/Edge --app window: tabs/address bar ke bagair, maximized (poori screen)
- Single-instance mutex: duplicate windows / flash khatam
- Dashboard server down ho to khud start karta hai
- Window title = "OKTIMAS Command Center" (always_on isi se detect karta hai)
"""
import os
import sys
import time
import json
import socket
import subprocess
import ctypes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8766
URL = "http://127.0.0.1:%d/?app=1" % PORT
TITLE_MARK = "OKTIMAS Command Center"
PYW = r"C:\Program Files\Python310\pythonw.exe"
DASH = os.path.join(ROOT, "dashboard_run.pyw")
LOG = os.path.join(ROOT, "logs", "desktop.log")
STATE = os.path.join(ROOT, "brain", "pca", "desktop_state.json")
MUTEX_NAME = "Global\\OKTIMAS_Desktop_Shell_v6"
ERROR_ALREADY_EXISTS = 183


def _log(msg):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def port_up(port=PORT, timeout=1.0):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except Exception as _e:
        return False


def find_browser():
    for exe in [
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
    ]:
        if os.path.exists(exe):
            return exe
    return None


def _app_hwnd():
    """OKTIMAS app window ka hwnd — title mark, ya load hote waqt URL title."""
    try:
        u32 = ctypes.windll.user32
        found = []

        def _cb(hwnd, _lp):
            try:
                if u32.IsWindowVisible(hwnd):
                    n = u32.GetWindowTextLengthW(hwnd)
                    if n:
                        buf = ctypes.create_unicode_buffer(n + 1)
                        u32.GetWindowTextW(hwnd, buf, n + 1)
                        t = buf.value or ""
                        if (TITLE_MARK in t or "OKTIMAS — Master Brain" in t
                                or ("127.0.0.1:%d" % PORT) in t):
                            found.append(hwnd)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            return True

        CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        u32.EnumWindows(CB(_cb), None)
        return found[0] if found else None
    except Exception as _e:
        return None


def window_open():
    """Koi OKTIMAS app window visible hai? (fast EnumWindows — no powershell)."""
    return _app_hwnd() is not None


def _maximize(hwnd):
    """Full screen guarantee — Chrome --start-maximized ignore kare to bhi."""
    try:
        u32 = ctypes.windll.user32
        u32.ShowWindow(hwnd, 3)          # SW_MAXIMIZE
        u32.SetForegroundWindow(hwnd)
        return True
    except Exception as _e:
        return False


def _last_open_age():
    try:
        with open(STATE, "r", encoding="utf-8") as f:
            ts = float(json.load(f).get("ts", 0))
        return max(0.0, time.time() - ts)
    except Exception as _e:
        return None


def _mark_open():
    try:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump({"ts": time.time(),
                       "at": time.strftime("%Y-%m-%d %H:%M:%S")}, f)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def ensure_dashboard(wait=25):
    if port_up():
        return True
    _log("dashboard DOWN — shell start kar raha hai")
    try:
        subprocess.Popen([PYW, DASH], cwd=ROOT,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception as e:
        _log("dashboard start fail: %s" % e)
        return False
    t0 = time.time()
    while time.time() - t0 < wait:
        if port_up():
            _log("dashboard UP")
            return True
        time.sleep(0.5)
    _log("dashboard start TIMEOUT")
    return False


def _open_window(exe):
    args = [exe, "--app=" + URL, "--start-maximized", "--window-position=0,0",
            "--no-first-run", "--no-default-browser-check",
            "--disable-session-crashed-bubble"]
    subprocess.Popen(args, cwd=ROOT)
    _log("app window launched: %s" % os.path.basename(exe))


def open_shell():
    """Return: already | recent | no-server | no-browser | opened"""
    if window_open():
        return "already"
    age = _last_open_age()
    if age is not None and age < 30:
        return "recent"
    if not ensure_dashboard():
        return "no-server"
    exe = find_browser()
    if not exe:
        return "no-browser"
    _open_window(exe)
    _mark_open()
    hwnd = None
    t0 = time.time()
    while time.time() - t0 < 10:
        hwnd = _app_hwnd()
        if hwnd:
            break
        time.sleep(0.4)
    if hwnd and _maximize(hwnd):
        _log("window maximized (hwnd=%s)" % hwnd)
    else:
        _log("maximize skipped — window not detected in 10s")
    return "opened"


def _acquire_mutex():
    try:
        k32 = ctypes.windll.kernel32
        handle = k32.CreateMutexW(None, False, MUTEX_NAME)
        if k32.GetLastError() == ERROR_ALREADY_EXISTS:
            k32.CloseHandle(handle)
            return None
        return handle
    except Exception as _e:
        return True


def _release_mutex(handle):
    """Sirf launch race serialize karni thi — handle chhodo warna always_on
    hamesha ke liye mutex pakar ke baith jayega aur manual reopen block hoga."""
    try:
        if type(handle) is int and handle:
            ctypes.windll.kernel32.CloseHandle(handle)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def launch():
    """Launcher entry — single instance guarantee ke saath window kholo."""
    m = _acquire_mutex()
    if m is None:
        _log("shell already launching — duplicate skip (flash guard)")
        return "already-running"
    try:
        result = open_shell()
        _log("shell result: %s" % result)
        if result == "opened":
            time.sleep(2.0)   # window render hone do — agli instance ko window dikhe
        return result
    except Exception as e:
        _log("shell error: %s" % e)
        return "error: %s" % str(e)[:160]
    finally:
        _release_mutex(m)


def status():
    return {
        "window": window_open(),
        "dashboard": port_up(),
        "browser": find_browser() or "",
        "last_open_age_sec": _last_open_age(),
        "url": URL,
    }


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        print(json.dumps(status(), indent=2, ensure_ascii=False))
    else:
        print(launch())
