"""
OKTIMAS ALWAYS-ON v2.0 — 24/7 keep-alive engine (no-flash edition)
=================================================================
Hassan ka hukam (2026-10-25):
- Dashboard window bar bar 1-2 sec ke liye flash hoti thi -> ab desktop
  window sirf BOOT par EK BAAR khulti hai (user band kare to respect).
- Web dashboard Chrome tab khud NAHI khulta — jab Hassan khud khole
  (jald apna domain dega).
- Desktop app = wahi web dashboard (brain/desktop_shell.py), fullscreen
  maximized — ek hi badan, ek hi server.

- Har 45s: dashboard (8766) zinda? warna restart (server only, koi window nahi)
- Boot par: dashboard ensure -> app window ek baar (agar pehle se na khuli ho)
- Heartbeat + live presence keep
- Startup folder shortcut (OKTIMAS_AlwaysOn.lnk) boot par isko chalata hai
=================================================================
"""
import os
import sys
import time
import socket
import shutil
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))


def _resolve_pythonw():
    """pythonw ko hardcode na karo — jo interpreter is script ko chala raha hai,
    usi ke saath wala pythonw use karo. (Purana code C:\\Program Files\\Python310
    hardcode karta tha jabke machine ka default C:\\Python315 hai — drift bug.)"""
    exe = sys.executable or ""
    if exe:
        cand = os.path.join(os.path.dirname(exe), "pythonw.exe")
        if os.path.isfile(cand):
            return cand
    cand = shutil.which("pythonw")
    if cand:
        return cand
    legacy = r"C:\Program Files\Python310\pythonw.exe"
    if os.path.isfile(legacy):
        return legacy
    return exe or "pythonw"


PYW = _resolve_pythonw()
DASH = os.path.join(ROOT, "dashboard_run.pyw")
PORT = 8766
URL = f"http://localhost:{PORT}/"
LOG = os.path.join(ROOT, "brain", "always_on_log.txt")

# Hassan: web tab khud na khule — sirf jab wo khud khole.
AUTO_OPEN_TAB = False


def log(msg):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")
    except Exception:
        pass


def port_up(port, host="127.0.0.1", timeout=2):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def start(path):
    try:
        subprocess.Popen([PYW, path], cwd=ROOT,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return True
    except Exception as e:
        log(f"start fail {os.path.basename(path)}: {e}")
        return False


def dashboard_window_open():
    """Sirf web dashboard ka browser TAB khula hai? (normal tab — not our app)."""
    try:
        import ctypes
        found = []
        u32 = ctypes.windll.user32

        def _cb(hwnd, _lp):
            try:
                if u32.IsWindowVisible(hwnd):
                    n = u32.GetWindowTextLengthW(hwnd)
                    buf = ctypes.create_unicode_buffer(n + 1)
                    u32.GetWindowTextW(hwnd, buf, n + 1)
                    t = buf.value or ""
                    if "OKTIMAS" in t and "AI Command Center" in t \
                            and "Command Center" not in t.replace("AI Command Center", ""):
                        found.append(True)
            except Exception:
                pass
            return True

        CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        u32.EnumWindows(CB(_cb), None)
        return bool(found)
    except Exception:
        return False


def open_tab():
    """Manual-only. AUTO_OPEN_TAB False hai to kuch nahi karta."""
    if not AUTO_OPEN_TAB:
        return
    flag = os.path.join(ROOT, "brain", ".dashboard_tab_%s.flag"
                        % time.strftime("%Y%m%d"))
    if os.path.exists(flag) or dashboard_window_open():
        return
    try:
        import webbrowser
        webbrowser.open(URL)
        with open(flag, "w") as f:
            f.write(time.strftime("%H:%M:%S"))
        log("dashboard tab opened (manual flag)")
    except Exception as e:
        log(f"tab open fail: {e}")


def ensure_dashboard():
    if not port_up(PORT):
        log("dashboard DOWN — restarting (server only)")
        start(DASH)
        time.sleep(8)
        if port_up(PORT):
            log("dashboard back UP")
        else:
            log("dashboard restart FAILED (check brain/dashboard_run_err.txt)")
        return True
    return False


_desktop_tried = False


def ensure_desktop_once():
    """Desktop app window sirf boot par ek baar — duplicate/flash guard.

    Policy: agar Hassan window band kare to hum zabardasti dobara nahi kholte.
    (Purana behavior: har 45s check + restart = 1-2 sec flash loop.)
    """
    global _desktop_tried
    if _desktop_tried:
        return False
    _desktop_tried = True
    try:
        from brain.desktop_shell import launch, window_open
        if window_open():
            log("desktop window already open — skip")
            return False
        res = launch()
        log(f"desktop boot launch: {res}")
        return res == "opened"
    except Exception as e:
        log(f"desktop launch err: {e}")
        return False


def _heartbeat():
    """Har loop cycle par timestamp — agent zinda hai to file fresh rahegi."""
    try:
        with open(os.path.join(ROOT, "brain", "heartbeat.json"), "w",
                  encoding="utf-8") as f:
            f.write('{"ts": "%s"}' % time.strftime("%Y-%m-%d %H:%M:%S"))
    except Exception:
        pass


def _install_crash_hook():
    """Uncaught exceptions capture — koi error chhupke se kabhi nahi marega."""
    import sys as _s
    import traceback as _tb

    def _hook(exc_type, exc, tb):
        try:
            with open(os.path.join(ROOT, "brain", "crash_log.txt"), "a",
                      encoding="utf-8") as f:
                f.write("%s UNCAUGHT %s: %s\n"
                        % (time.strftime("%Y-%m-%d %H:%M:%S"),
                           exc_type.__name__, exc))
                frames = _tb.format_tb(tb)
                if frames:
                    f.write(frames[-1])
        except Exception:
            pass
        _s.__excepthook__(exc_type, exc, tb)

    _s.excepthook = _hook


_install_crash_hook()


def main():
    log("ALWAYS-ON v2 start (no-flash, no auto tab)")
    first = True
    while True:
        try:
            if first:
                first = False
                if not port_up(PORT):
                    start(DASH)
                    time.sleep(8)
                open_tab()                 # AUTO_OPEN_TAB=False -> no-op
                ensure_desktop_once()      # window sirf ek baar, fullscreen
                try:
                    from brain.live_presence import start_presence
                    start_presence()
                    log("live presence ON")
                except Exception as e:
                    log(f"presence err: {e}")
            ensure_dashboard()
            _heartbeat()
        except Exception as e:
            log(f"loop err: {e}")
        time.sleep(45)


if __name__ == "__main__":
    main()
