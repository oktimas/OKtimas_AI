"""
WAVE-16 — LIVE PRESENCE (flagship): agent ki nazar HAMESHA screen par.
(1) ALWAYS-ON CURSOR — chhota cyan dot jo REAL mouse cursor ke sath chalta hai.
    Click-through (WS_EX_TRANSPARENT) — kabhi focus/taskbar-flash NAHI.
(2) LIVE SCREEN WATCHER — offline: active window title + screen-change
    detection, events brain/live_watch.json mein. Koi image save nahi,
    koi LLM call nahi — 100% muft.
"""
import ctypes
import json
import os
import threading
import time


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


_BRAIN = os.path.dirname(os.path.abspath(__file__))
_WATCH_FILE = os.path.join(_BRAIN, "live_watch.json")

PRESENCE = {"running": False, "overlay_on": False, "stop": False}
STATE = {"events": [], "window": "", "screen_changes": 0, "started": None}

_EVENT_CAP = 200
_WATCH_INTERVAL = 2.0
_CHANGE_THROTTLE = 4.0

# Hassan ka hukam (screenshot): cursor yahin khara rahe — taskbar ke UPAR,
# tray se left. Taskbar par direct rakhne se z-order fight hoti hai
# (taskbar har second redraw → cursor flicker karta hai).
PARK_DX = 339   # x = 1027 — white line aur weather ke darmiyan, bilkul center
PARK_DY = 26    # y = 742 — taskbar icons ki line ke barabar, thora neeche


def _log_event(kind, msg):
    STATE["events"].append({"ts": time.strftime("%H:%M:%S"), "kind": kind,
                            "msg": str(msg)[:140]})
    if len(STATE["events"]) > _EVENT_CAP:
        del STATE["events"][:-_EVENT_CAP]
    try:
        tmp = _WATCH_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"window": STATE["window"],
                       "screen_changes": STATE["screen_changes"],
                       "events": STATE["events"]}, f, ensure_ascii=False)
        os.replace(tmp, _WATCH_FILE)
    except OSError:
        pass


def _active_window_title():
    try:
        u32 = ctypes.windll.user32
        hwnd = u32.GetForegroundWindow()
        n = u32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 1)
        u32.GetWindowTextW(hwnd, buf, n + 1)
        return (buf.value or "").strip()
    except Exception as _e:
        return ""


def _screen_hash():
    """Corner ka chhota sample — fast change detection, koi image save nahi."""
    try:
        from PIL import ImageGrab
        im = ImageGrab.grab(bbox=(0, 0, 48, 48))
        b = im.tobytes()
        h = 0
        for i in range(0, len(b), 997):
            h = ((h * 33) ^ b[i]) & 0xFFFFFFFF
        return h
    except Exception as _e:
        return None


def _watch_loop():
    last_hash = _screen_hash()
    last_change = 0.0
    while not PRESENCE["stop"]:
        try:
            t = _active_window_title()
            if t != STATE["window"]:
                STATE["window"] = t
                _log_event("window", t or "(desktop)")
            h = _screen_hash()
            now = time.time()
            if (h is not None and last_hash is not None and h != last_hash
                    and now - last_change > _CHANGE_THROTTLE):
                last_change = now
                STATE["screen_changes"] += 1
                _log_event("screen", "screen par activity hui")
            if h is not None:
                last_hash = h
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        time.sleep(_WATCH_INTERVAL)


class _POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def _cursor_overlay():
    """Cyan dot — real cursor ke sath. Click-through: kabhi interfere nahi."""
    try:
        import tkinter as tk
    except Exception as _e:
        return
    try:
        root = tk.Tk()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.configure(bg="magenta")
        try:
            root.attributes("-transparentcolor", "magenta")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        W, H = 20, 20
        cv = tk.Canvas(root, width=W, height=H, bg="magenta",
                       highlightthickness=0)
        cv.pack()
        cv.create_polygon(
            1, 1, 1, 18, 5.5, 14, 8, 20, 10, 19, 7.6, 13.5, 12.5, 13.5,
            fill="black", outline="black")
        root.geometry("%dx%d+-100+-100" % (W, H))
        root.update_idletasks()
        root.withdraw()

        u32 = ctypes.windll.user32
        hwnd = u32.GetParent(root.winfo_id()) or root.winfo_id()
        st = u32.GetWindowLongW(hwnd, -20)
        u32.SetWindowLongW(hwnd, -20, st | 0x00000020 | 0x00080000)

        sw, sh = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
        pos = {"x": -100, "y": -100}
        tick = {"n": 0}
        PRESENCE["overlay_on"] = True

        def follow():
            if PRESENCE["stop"]:
                try:
                    root.destroy()
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
                return
            try:
                nx, ny = sw - PARK_DX, sh - PARK_DY   # Hassan ka hukam: yahin
                if nx != pos["x"] or ny != pos["y"]:
                    pos["x"], pos["y"] = nx, ny
                    root.geometry("+%d+%d" % (nx, ny))
                    root.deiconify()
                tick["n"] += 1
                if tick["n"] % 60 == 0:   # ~2s: topmost re-assert (taskbar cover se bachao)
                    try:
                        root.attributes("-topmost", True)
                    except Exception as _e:
                        _sf_log(__file__, 0, _e)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            root.after(30, follow)

        root.after(30, follow)
        root.mainloop()
    except Exception as _e:
        PRESENCE["overlay_on"] = False


def start_presence():
    if PRESENCE["running"]:
        return "⚠️ Presence pehle se chal rahi hai"
    PRESENCE["stop"] = False
    STATE["started"] = time.strftime("%H:%M:%S")
    threading.Thread(target=_watch_loop, daemon=True,
                     name="oktimas-presence-watch").start()
    threading.Thread(target=_cursor_overlay, daemon=True,
                     name="oktimas-presence-cursor").start()
    PRESENCE["running"] = True
    return ("✅ LIVE PRESENCE ON — agent ki nazar hamesha screen par\n"
            "   👁️ watcher: window + screen activity (offline)\n"
            "   🔵 cursor: cyan dot real mouse ke sath"
            " (click-through — kabhi tang nahi karega)")


def stop_presence():
    if not PRESENCE["running"]:
        return "⚠️ Presence chal nahi rahi"
    PRESENCE["stop"] = True
    PRESENCE["running"] = False
    PRESENCE["overlay_on"] = False
    return "✅ Presence band — cursor dot gaya, watcher ruka"


def presence_status():
    ev = STATE["events"][-6:][::-1]
    lines = ["👁️ LIVE PRESENCE STATUS", "─" * 40,
             "Watcher : %s (har %.0fs tick)"
             % ("ON" if PRESENCE["running"] else "OFF", _WATCH_INTERVAL),
             "Cursor  : %s (click-through)"
             % ("ON 🔵" if PRESENCE["overlay_on"] else "off"),
             "Window  : %s" % (STATE["window"] or "(unknown)"),
             "Screen changes : %d" % STATE["screen_changes"],
             "Events  : %d (cap %d)" % (len(STATE["events"]), _EVENT_CAP)]
    if STATE["started"]:
        lines.append("Started : %s" % STATE["started"])
    if ev:
        lines.append("")
        lines.append("RECENT:")
        for e in ev:
            lines.append("  [%s] %s — %s" % (e["ts"], e["kind"], e["msg"]))
    return "\n".join(lines)


def presence_command(text):
    t = (text or "").lower().strip()
    if t.startswith("presence off") or t.startswith("presence stop") \
            or t.startswith("presence band"):
        return stop_presence()
    if t.startswith("presence on") or t.startswith("presence start") \
            or t == "presence":
        return start_presence()
    if t.startswith("presence events"):
        ev = STATE["events"][-20:][::-1]
        if not ev:
            return "👁️ Koi event nahi abhi tak."
        return "\n".join("[%s] %s — %s" % (e["ts"], e["kind"], e["msg"])
                         for e in ev)
    return presence_status()
