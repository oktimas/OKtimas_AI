"""
OKTIMAS COMPUTER USE AGENT v4.0 — AGENTIC VISION LOOP
================================================================
World-class architecture (Claude Computer Use / OpenAI Operator jaisa):
  OBSERVE → THINK → ACT → VERIFY → ADAPT (har step par)

- Grid overlay screenshots (exact coordinates vision se)
- Gemini Vision (2.5 Flash) + OpenRouter fallback
- Error recovery — fail hone par LLM doosra raasta try karta hai
- Human-like Bezier cursor, macros, tasks, scheduler
================================================================
"""
import os
import json
import re
import time
import atexit
import base64
import math
import threading
import random
import subprocess
from datetime import datetime, timedelta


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


try:
    import pyautogui
    import pyperclip
    PYAUTOGUI_OK = True
except Exception:
    PYAUTOGUI_OK = False
    print("[CU] pip install pyautogui pyperclip")

try:
    from PIL import Image, ImageChops
    PIL_OK = True
except Exception:
    PIL_OK = False

try:
    import pytesseract
    for _p in [r"C:\Program Files\Tesseract-OCR\tesseract.exe",
               r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"]:
        if os.path.exists(_p):
            pytesseract.pytesseract.tesseract_cmd = _p
            break
    OCR_OK = True
except ImportError:
    OCR_OK = False

try:
    import pygetwindow as gw
    WINDOW_OK = True
except Exception:
    WINDOW_OK = False


def _cursor_pos():
    import ctypes
    class _P(ctypes.Structure):
        _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
    p = _P()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(p))
    return (int(p.x), int(p.y))


class _AgentCursor:
    """OKTIMAS ka apna BLACK cursor — borderless topmost ring overlay.
    Background thread mein chalta hai (Tk owner thread) — caller par sirf
    queue.put (~1μs), turbo moves/clicks ki speed pe koi asar nahi.
    Hassan ka hukam: 'ai agent ka apna curser ho, black colour ka'."""

    SIZE = 46

    def __init__(self):
        self._root = None
        import queue
        self._q = queue.Queue()
        self._hide_at = 0.0
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            import tkinter as tk
            s = self.SIZE
            root = tk.Tk()
            root.overrideredirect(True)
            root.attributes("-topmost", True)
            try:
                root.attributes("-transparentcolor", "magenta")
                bg = "magenta"
            except Exception as _e:
                bg = "black"
            cv = tk.Canvas(root, width=s, height=s, bg=bg,
                           highlightthickness=0)
            cv.pack()
            cv.create_oval(3, 3, s - 3, s - 3, outline="black", width=4)
            cv.create_oval(s // 2 - 5, s // 2 - 5, s // 2 + 5, s // 2 + 5,
                           fill="black")
            root.geometry(f"+{-s}+{-s}")
            root.withdraw()
            # CLICK-THROUGH: poora overlay mouse ke liye transparent — kabhi
            # focus/click steal nahi karta (warna 24h LIVE ring browser tab
            # ke upar click kha jati thi -> window aage aati + taskbar flash)
            try:
                root.update_idletasks()
                import ctypes
                _u32 = ctypes.windll.user32
                _hwnd = _u32.GetParent(root.winfo_id()) or root.winfo_id()
                _GWL_EXSTYLE = -20
                _WS_EX_TRANSPARENT = 0x00000020
                _WS_EX_LAYERED = 0x00080000
                _st = _u32.GetWindowLongW(_hwnd, _GWL_EXSTYLE)
                _u32.SetWindowLongW(_hwnd, _GWL_EXSTYLE,
                                    _st | _WS_EX_TRANSPARENT | _WS_EX_LAYERED)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            self._root = root
            self._last = (-1, -1)
            while True:
                try:
                    item = self._q.get(timeout=0.05)
                except Exception as _e:
                    item = "tick"
                try:
                    if item == "p_on":
                        self._persistent = True
                    elif item == "p_off":
                        self._persistent = False
                        root.withdraw()
                        self._last = (-1, -1)
                    elif item == "hide":
                        root.withdraw()
                        self._last = (-1, -1)
                    elif item != "tick":
                        x, y, hold_ms = item
                        root.deiconify()
                        root.geometry(
                            f"+{int(x) - s // 2}+{int(y) - s // 2}")
                        self._last = (int(x), int(y))
                        self._hide_at = (time.perf_counter()
                                         + hold_ms / 1000.0)
                    if getattr(self, "_persistent", False):
                        # 24h LIVE: ring cursor ka peecha karti hai
                        try:
                            pt = _cursor_pos()
                            if abs(pt[0] - self._last[0]) > 2 or \
                               abs(pt[1] - self._last[1]) > 2:
                                root.deiconify()
                                root.geometry(
                                    f"+{pt[0] - s // 2}+{pt[1] - s // 2}")
                                self._last = pt
                        except Exception as _e:
                            _sf_log(__file__, 0, _e)
                    elif (self._hide_at
                            and time.perf_counter() >= self._hide_at):
                        try:
                            if root.state() != "withdrawn":
                                root.withdraw()
                        except Exception as _e:
                            _sf_log(__file__, 0, _e)
                    root.update()
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
        except Exception as e:
            print(f"[CU] AgentCursor thread: {e}")

    def show_at(self, x, y, hold_ms=400):
        """Ring (x, y) par dikhao, hold_ms baad khud hide (~1μs caller)."""
        try:
            self._q.put((x, y, hold_ms))
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    def flash_at(self, x, y, ms=250):
        self.show_at(x, y, hold_ms=ms)

    def hide(self):
        try:
            self._q.put("hide")
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    def set_persistent(self, on):
        """24h LIVE mode: ring hamesha cursor ke sath chalti hai."""
        try:
            self._persistent = bool(on)
            self._q.put("p_on" if on else "p_off")
        except Exception as _e:
            _sf_log(__file__, 0, _e)


class ComputerUse:
    """TOP LEVEL Computer Use Agent"""

    SCREENSHOT_DIR = "screenshots"
    LOG_FILE = "brain/cu_log.json"
    TASKS_FILE = "brain/cu_tasks.json"
    MACROS_FILE = "brain/cu_macros.json"
    SPEED_FILE = "brain/cu_speed.json"

    FAST = 0.15
    NORMAL = 0.3
    SLOW = 0.6

    def __init__(self):
        os.makedirs(self.SCREENSHOT_DIR, exist_ok=True)
        self._win_timer_set = False
        if PYAUTOGUI_OK:
            pyautogui.FAILSAFE = True
            pyautogui.PAUSE = 0.05
            self._set_windows_timer_1ms()
        self.log = self._load_json(self.LOG_FILE, [])
        self.tasks = self._load_json(self.TASKS_FILE, {"queue": [], "done": [], "scheduled": []})
        self.macros = self._load_json(self.MACROS_FILE, {})
        # TURBO speed mode (Wave-9): "turbo" = robot-speed (insan se 10000x
        # tez moves), "human" = Fitts/bezier/tremor (stealth-realistic),
        # "auto" = local apps turbo + browser human
        sp = self._load_json(self.SPEED_FILE, {})
        self.speed_mode = sp.get("mode", "turbo")
        self._elem_cache = {}   # target -> (x, y, screen_hash, ts)
        self._log_lock = threading.Lock()
        self._log_dirty = False
        # Background flusher GIL 5ms chunks mein hold karta hai — movement
        # thread ke liye 0.5ms switching (hiccup kam)
        try:
            import sys
            sys.setswitchinterval(0.0005)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        threading.Thread(target=self._log_flusher, daemon=True).start()
        atexit.register(self.flush_log)
        self.background_threads = {}
        self.recording = False
        self.recorded_actions = []
        self._monitors = None
        print("[CU] AGENTIC VISION LOOP v4.0 Ready")

    def _set_windows_timer_1ms(self):
        """Windows sleep granularity 15.6ms -> 1ms (movement timing accuracy)"""
        if self._win_timer_set:
            return
        try:
            import ctypes
            ctypes.windll.winmm.timeBeginPeriod(1)
            self._win_timer_set = True
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    def _no_pause(self):
        """Context manager: pyautogui.PAUSE=0 — step_delay khud timing karta hai"""
        import contextlib

        @contextlib.contextmanager
        def _ctx():
            old = pyautogui.PAUSE
            pyautogui.PAUSE = 0
            try:
                yield
            finally:
                pyautogui.PAUSE = old
        return _ctx()

    def _paced_sleep(self, t0, i, step_delay, disp=0.0, min_gap=0.004):
        """Deadline sleep + anti-burst: har do cursor motions ke beech aisa gap
        rahe ke apparent velocity < ~3500px/s (human max range) — back-to-back
        SetCursorPos spikes OS-level detection ka fingerprint hain.
        Hiccup par schedule stretch — insaan ki tarah move thora lamba."""
        gap = min_gap
        if disp > 0:
            gap = max(min_gap, disp / 3500.0)
        remain = t0 + i * step_delay - time.perf_counter()
        if remain >= gap:
            time.sleep(remain)
            return t0
        time.sleep(gap)
        return time.perf_counter() - i * step_delay

    # ============================================================
    # WAVE-9 TURBO ENGINE — robot-speed automation
    # ============================================================
    def set_speed(self, mode=""):
        """'pc speed turbo|human|auto|status' — turbo = instant moves
        (0.0001s vs Fitts 1.07s), human = research-grade stealth moves."""
        m = (mode or "").strip().lower()
        if m in ("", "status", "haal"):
            cur = self.speed_mode
            return ("⚡ OKTIMAS SPEED MODE: %s\n"
                    "   turbo = ROBOT-SPEED — moves instant (0.0001s), JPEG vision\n"
                    "          pipeline, kam sleeps. Insan se 10,000x tez.\n"
                    "   human = Fitts+Bezier+tremor — stealth-realistic (detection\n"
                    "          ke liye). 600px move ≈ 1s (insani speed).\n"
                    "   auto  = browser/social apps par human, baqi par turbo.\n"
                    "   Badlo: pc speed turbo | pc speed human | pc speed auto"
                    % cur)
        if m not in ("turbo", "human", "auto"):
            return "❌ Mode sirf: turbo | human | auto | status"
        self.speed_mode = m
        self._save_json(self.SPEED_FILE, {"mode": m,
                                          "ts": datetime.now().isoformat(timespec="seconds")})
        self._record("speed", m)
        if m == "turbo":
            return ("⚡⚡ TURBO MODE ON — ab automation ROBOT-SPEED chalegi.\n"
                    "   Moves: 0.0001s (pehle 1.07s) | vision: JPEG 90KB (pehle PNG 153KB)\n"
                    "   Insan se tez — competitor koi is speed ka automation nahi deta.")
        if m == "human":
            return ("🧠 HUMAN MODE ON — Fitts/bezier/tremor stealth moves.\n"
                    "   (Screen-recording / detection-sensitive kaam ke liye)")
        return "🤖 AUTO MODE ON — local apps turbo, browser/social human."

    def _cursor_flash(self, x, y, hold=350):
        """Turbo hot-path flash — overlay creation DEFER (20ms timer) karta
        hai, warna pehli call thread-start ka kharcha <50ms turbo budget
        mein daal deti hai (golden cu-turbo-move ne catch kiya tha)."""
        try:
            c = getattr(self, "_agent_cursor_obj", None)
            if c is None:
                threading.Timer(0.02, self._acursor).start()
                return
            c.show_at(x, y, hold)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    def _acursor(self):
        """Agent ka apna BLACK cursor overlay (lazy singleton, 24h LIVE)."""
        c = getattr(self, "_agent_cursor_obj", None)
        if c is None:
            c = _AgentCursor()
            self._agent_cursor_obj = c
            # WAVE-18 (naya hukam): default FLASH mode — ring sirf automation
            # actions par dikhe, kaam ke baad khud hide ho. "Idhar udhar" nahi.
            # 24h live chahiye to command: cursor live on
        return c

    def set_cursor_live(self, mode=""):
        """'cursor live on|off|status' — 24h black ring cursor ke sath."""
        m = (mode or "").strip().lower()
        c = self._acursor()
        if m in ("", "status", "haal"):
            on = getattr(c, "_persistent", False)
            return ("🖤 OKTIMAS Cursor: %s — badlo: cursor live on|off"
                    % ("24h LIVE (hamesha cursor ke sath)" if on
                       else "flash mode (sirf actions par)"))
        if m in ("on", "live"):
            c.set_persistent(True)
            self._record("cursor_live", "on")
            return ("🖤 OKTIMAS CURSOR 24h LIVE ON — black ring ab hamesha "
                    "cursor ke sath chalegi (band karne: cursor live off)")
        if m == "off":
            c.set_persistent(False)
            self._record("cursor_live", "off")
            return "🖤 Cursor flash mode par — ring sirf actions par dikhegi"
        return "❌ cursor live on|off|status"

    def _is_turbo(self):
        if self.speed_mode == "turbo":
            return True
        if self.speed_mode == "auto":
            # AUTO: browser/social apps par insani moves (detection-safe),
            # baqi sab par robot-speed
            return not self._fg_is_browser()
        return False

    _BROWSER_HINTS = ("chrome", "edge", "firefox", "brave", "opera",
                      "whatsapp", "youtube", "instagram", "facebook",
                      "twitter", "telegram", "tiktok", "linkedin",
                      "gmail", "outlook", "messenger")

    def _fg_is_browser(self):
        try:
            import ctypes
            u = ctypes.windll.user32
            hwnd = u.GetForegroundWindow()
            if not hwnd:
                return False
            n = u.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(hwnd, buf, n + 1)
            t = (buf.value or "").lower()
            return any(h in t for h in self._BROWSER_HINTS)
        except Exception as _e:
            return False

    def _turbo_move(self, x, y):
        """Instant cursor move — SetCursorPos direct (no path, no timing)."""
        try:
            import ctypes
            x, y = int(x), int(y)
            try:
                sw, sh = pyautogui.size()
            except Exception as _e:
                sw, sh = 1366, 768
            if not (0 <= x < sw and 0 <= y < sh):
                return f"❌ Coords out of bounds ({x}, {y})"
            ctypes.windll.user32.SetCursorPos(x, y)
            self._cursor_flash(x, y, 350)
            return f"✅ Turbo-move ({x}, {y}) [0.0001s]"
        except Exception as e:
            return f"❌ {e}"

    def _turbo_click(self, x, y, button="left", clicks=1):
        """Instant click — SetCursorPos + mouse_event (PAUSE=0, 0ms)."""
        try:
            import ctypes
            user32 = ctypes.windll.user32
            x, y = int(x), int(y)
            user32.SetCursorPos(x, y)
            bmap = {"left": (2, 4), "right": (8, 16), "middle": (0x20, 0x40)}
            down, up = bmap.get(button, (2, 4))
            for _ in range(int(clicks)):
                user32.mouse_event(down, 0, 0, 0, 0)
                user32.mouse_event(up, 0, 0, 0, 0)
            self._record("turbo_click", f"({x}, {y}) {button} x{clicks}")
            self._cursor_flash(x, y, 300)
            return f"✅ Turbo-click ({x}, {y}) {button}"
        except Exception as e:
            return f"❌ {e}"

    def _fast_shot(self):
        """FAST capture: mss (DXGI-level) → fallback PIL ImageGrab."""
        try:
            import mss
            with mss.mss() as sct:
                mon = sct.monitors[1]
                shot = sct.grab(mon)
                from PIL import Image as _Im
                return _Im.frombytes("RGB", shot.size, shot.rgb)
        except Exception as _e:
            from PIL import ImageGrab
            return ImageGrab.grab()

    def _vision_shot(self, tag="vt"):
        """TURBO screenshot pipeline: fast shot → grid → JPEG q55 → TEMP dir.
        mss se ImageGrab se bhi tez capture (0.02s vs 0.07s)."""
        try:
            img = self._fast_shot()
            if PIL_OK:
                from PIL import ImageDraw, ImageFont
                draw = ImageDraw.Draw(img)
                w, h = img.size
                try:
                    font = ImageFont.truetype("arial.ttf", 14)
                except Exception as _e:
                    font = ImageFont.load_default()
                for gx in range(0, w, 200):
                    draw.line([(gx, 0), (gx, h)], fill=(255, 0, 0), width=1)
                    if gx > 0:
                        draw.text((gx + 3, 3), str(gx), fill=(255, 255, 0), font=font)
                for gy in range(0, h, 200):
                    draw.line([(0, gy), (w, gy)], fill=(255, 0, 0), width=1)
                    if gy > 0:
                        draw.text((3, gy + 3), str(gy), fill=(255, 255, 0), font=font)
            import tempfile
            path = os.path.join(tempfile.gettempdir(),
                                f"okt_vision_{tag}_{int(time.time() * 1000) % 100000000}.jpg")
            img.save(path, "JPEG", quality=55)
            return path
        except Exception as e:
            print(f"[CU] vision_shot: {e}")
            return None

    def _screen_hash(self):
        """16x16 grayscale thumb ka hash — element cache validity ke liye.
        Screen badla to cache invalid, nahi to vision call SKIP."""
        try:
            return hash(self._fast_shot().convert("L").resize((16, 16)).tobytes())
        except Exception as _e:
            return None

    def _zoom_locate(self, target, cx, cy, radius=280):
        """ACCURACY FIX ('dekh nahi pata'): purane coords ke ird-gird
        ±radius crop → 2x upscale → 50px fine grid → dobara precise locate.
        Chhoti image = fast call + 4x zyada precision."""
        try:
            img = self._fast_shot()
            w, h = img.size
            cx, cy = int(cx), int(cy)
            x1, y1 = max(0, cx - radius), max(0, cy - radius)
            x2, y2 = min(w, cx + radius), min(h, cy + radius)
            if x2 - x1 < 40 or y2 - y1 < 40:
                return None
            crop = img.crop((x1, y1, x2, y2))
            crop = crop.resize((crop.width * 2, crop.height * 2))
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(crop)
            try:
                font = ImageFont.truetype("arial.ttf", 13)
            except Exception as _e:
                font = ImageFont.load_default()
            for gx in range(0, crop.width, 100):
                draw.line([(gx, 0), (gx, crop.height)], fill=(255, 0, 0), width=1)
                real = x1 + gx // 2
                if gx > 0:
                    draw.text((gx + 2, 2), str(real), fill=(255, 255, 0), font=font)
            for gy in range(0, crop.height, 100):
                draw.line([(0, gy), (crop.width, gy)], fill=(255, 0, 0), width=1)
                real = y1 + gy // 2
                if gy > 0:
                    draw.text((2, gy + 2), str(real), fill=(255, 255, 0), font=font)
            import tempfile
            path = os.path.join(tempfile.gettempdir(),
                                f"okt_zoom_{int(time.time() * 1000) % 100000000}.jpg")
            crop.save(path, "JPEG", quality=60)
            q = (f'Yeh ZOOMED crop hai (2x upscale, red grid har 100px = 50 asli px, '
                 f'yellow numbers = ASLI screen coordinates). '
                 f'"{target}" ka EXACT CENTER do ASLI screen coordinates me.\n'
                 f'Reply ONLY JSON: {{"found": true, "x": <int>, "y": <int>, '
                 f'"label": "<naam>"}} ya {{"found": false}}')
            r = self._ask_vision(path, q, retries=1)
            if not r:
                return None
            m = re.search(r'\{[^{}]*\}', r, re.S)
            if not m:
                return None
            try:
                d = json.loads(m.group(0))
                if d.get("found") and isinstance(d.get("x"), (int, float)) \
                   and isinstance(d.get("y"), (int, float)):
                    xi, yi = int(d["x"]), int(d["y"])
                    if 0 <= xi < w and 0 <= yi < h:
                        return (xi, yi, d.get("label", target))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            return None
        except Exception as e:
            print(f"[CU] zoom_locate: {e}")
            return None

    # ============================================================
    # JSON UTILS
    # ============================================================
    def _load_json(self, path, default):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 551, _e)
                pass
        return default

    def _save_json(self, path, data):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 560, _e)
            pass

    def _record(self, action, details=""):
        """In-memory append only — disk I/O background flusher karta hai
        (OneDrive sync locks disk writes ko variable-time bana dete hain,
        movement timing pollute na ho isliye blocking write yahan nahi)"""
        with self._log_lock:
            self.log.append({
                "t": datetime.now().strftime("%H:%M:%S"),
                "a": action,
                "d": str(details)[:200]
            })
            self.log = self.log[-2000:]
            self._log_dirty = True

    def _log_flusher(self):
        while True:
            time.sleep(1.5)
            try:
                if self._log_dirty:
                    self.flush_log()
            except Exception as _e:
                _sf_log(__file__, 0, _e)

    def flush_log(self):
        """Pending log entries disk par likho (synchronous)"""
        with self._log_lock:
            if not self._log_dirty:
                return
            snapshot = list(self.log)
            self._log_dirty = False
        self._save_json(self.LOG_FILE, snapshot)

    def _is_stopped(self):
        try:
            from brain.stop_manager import stop_manager
            return stop_manager.is_stopped()
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 598, _e)
            return False

    # ============================================================
    # MONITORS — Multi-screen support (FIXED)
    # ============================================================
    def get_monitors(self):
        """Saari screens (multi-monitor) — FIXED"""
        if self._monitors:
            return self._monitors

        try:
            import ctypes

            user32 = ctypes.windll.user32
            user32.SetProcessDPIAware()

            monitors = []

            class RECT(ctypes.Structure):
                _fields_ = [
                    ("left", ctypes.c_long),
                    ("top", ctypes.c_long),
                    ("right", ctypes.c_long),
                    ("bottom", ctypes.c_long)
                ]

            MonitorEnumProc = ctypes.WINFUNCTYPE(
                ctypes.c_int,
                ctypes.c_ulong,
                ctypes.c_ulong,
                ctypes.POINTER(RECT),
                ctypes.c_double
            )

            def cb(hMonitor, hdcMonitor, lprcMonitor, dwData):
                r = lprcMonitor.contents
                monitors.append({
                    "left": int(r.left),
                    "top": int(r.top),
                    "right": int(r.right),
                    "bottom": int(r.bottom),
                    "width": int(r.right - r.left),
                    "height": int(r.bottom - r.top)
                })
                return 1

            user32.EnumDisplayMonitors(0, 0, MonitorEnumProc(cb), 0)
            if monitors:
                self._monitors = monitors
                return monitors
        except Exception as e:
            print(f"[CU] Monitor enum error: {e}")

        # Fallback
        try:
            w, h = pyautogui.size()
            self._monitors = [{"left": 0, "top": 0, "right": w, "bottom": h,
                                "width": w, "height": h}]
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 657, _e)
            self._monitors = [{"left": 0, "top": 0, "right": 1366, "bottom": 768,
                                "width": 1366, "height": 768}]
        return self._monitors

    # ============================================================
    # SCREENSHOT & VISION
    # ============================================================
    def take_screenshot(self, tag="cu"):
        if not PYAUTOGUI_OK:
            return None
        path = os.path.join(
            self.SCREENSHOT_DIR,
            f"{tag}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]}.png"
        )
        try:
            img = pyautogui.screenshot()
            img.save(path)
            return path
        except Exception as e:
            print(f"[CU] Screenshot: {e}")
            return None

    def _b64(self, path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def _grid_overlay(self, image_path, cell=200):
        """
        Screenshot par red grid lines + yellow coordinate labels.
        Vision model grid labels padh kar EXACT x,y de pata hai
        (Set-of-Mark prompting technique).
        """
        if not PIL_OK:
            return image_path
        try:
            from PIL import ImageDraw, ImageFont
            img = Image.open(image_path).convert("RGB")
            draw = ImageDraw.Draw(img)
            w, h = img.size
            try:
                font = ImageFont.truetype("arial.ttf", 16)
            except Exception as _e:
                font = ImageFont.load_default()
            for gx in range(0, w, cell):
                draw.line([(gx, 0), (gx, h)], fill=(255, 0, 0), width=1)
                if gx > 0:
                    draw.text((gx + 3, 3), str(gx), fill=(255, 255, 0), font=font)
            for gy in range(0, h, cell):
                draw.line([(0, gy), (w, gy)], fill=(255, 0, 0), width=1)
                if gy > 0:
                    draw.text((3, gy + 3), str(gy), fill=(255, 255, 0), font=font)
            out = image_path.replace(".png", "_grid.png")
            img.save(out)
            return out
        except Exception as e:
            print(f"[CU] Grid overlay: {e}")
            return image_path

    def _gemini_vision(self, image_path, question):
        """Gemini Vision — SAARI keys try karta hai, 401/429 par rotate"""
        try:
            from brain.key_manager import key_manager
            from google import genai
            from PIL import Image
            img = Image.open(image_path)

            keys = list(key_manager.keys.get("GEMINI", []))
            if not keys:
                key = key_manager.get_key("GEMINI")
                keys = [key] if key else []
            if not keys:
                print("[CU] Gemini: koi key nahi")
                return None

            for key in keys:
                if self._is_stopped():
                    return None
                client = genai.Client(api_key=key)
                for model in ["gemini-2.5-flash", "gemini-2.0-flash"]:
                    if self._is_stopped():
                        return None
                    try:
                        print(f"[CU] Gemini Vision: {model}")
                        response = client.models.generate_content(
                            model=model,
                            contents=[question, img]
                        )
                        if response.text and response.text.strip():
                            return response.text.strip()
                    except Exception as e:
                        err = str(e)
                        print(f"[CU] Gemini {model}: {err[:100]}")
                        if any(x in err for x in ["UNAUTHENTICATED", "401", "403",
                                                  "API key", "PERMISSION", "invalid"]):
                            # Yeh key zinda nahi — 1 ghanta cooldown + rotate
                            key_manager.mark_failed("GEMINI", key, cooldown_seconds=3600)
                            print("[CU] Gemini key dead — agli key try karta hoon")
                            break
                        if any(x in err for x in ["429", "RESOURCE_EXHAUSTED", "quota"]):
                            key_manager.mark_failed("GEMINI", key, cooldown_seconds=120)
                            print("[CU] Gemini rate limit — agli key try karta hoon")
                            break
        except ImportError:
            print("[CU] google-genai nahi — pip install google-genai")
        except Exception as e:
            print(f"[CU] Gemini vision: {str(e)[:80]}")
        return None

    def _ask_vision(self, image_path, question, retries=2):
        """Vision chain: Gemini (best) → OpenRouter free models"""
        # 1. GEMINI — sab se accurate vision
        g = self._gemini_vision(image_path, question)
        if g:
            return g
        # 2. OPENROUTER — free vision models (2026-09 verified)
        try:
            from brain.key_manager import key_manager
            key = key_manager.get_key("OPENROUTER")
            if not key:
                return None
            import requests
            b64 = self._b64(image_path)
            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://oktimas.ai",
                "X-Title": "OKTIMAS"
            }
            models = [
                "openrouter/free",
                "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
                "qwen/qwen3.8-27b:free",
                "google/gemma-4-31b-it:free",
                "google/gemma-4-26b-a4b-it:free",
            ]
            for model in models:
                for attempt in range(retries):
                    if self._is_stopped():
                        return None
                    try:
                        res = requests.post(url, headers=headers, json={
                            "model": model,
                            "messages": [{"role": "user", "content": [
                                {"type": "text", "text": question},
                                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
                            ]}]
                        }, timeout=60)
                        if res.status_code == 200:
                            content = res.json()['choices'][0]['message']['content'].strip()
                            if content:
                                return content
                        elif res.status_code == 404:
                            # Model hat gaya — agli model par jao
                            print(f"[CU] Vision model gone: {model}")
                            break
                        elif res.status_code == 429:
                            time.sleep(3)
                            continue
                        elif res.status_code == 401:
                            key_manager.mark_failed("OPENROUTER", key, cooldown_seconds=3600)
                            return None
                    except Exception as _e:
                        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                            _sf_log(__file__, 820, _e)
                        time.sleep(1)
                        continue
        except Exception as e:
            print(f"[CU] Vision: {str(e)[:80]}")
        return None

    def see_screen(self, detailed=False):
        path = self.take_screenshot("see")
        if not path:
            return "❌ Screenshot fail"
        if detailed:
            q = ("Yeh screen tafseel se dekho:\n"
                 "1. Kaunsa app khula hai?\n"
                 "2. Kya kya elements hain (buttons, text, images)?\n"
                 "3. Cursor kahan hai?\n"
                 "4. Kya actionable cheezein hain?\n"
                 "Roman Urdu mein 5-8 lines.")
        else:
            q = "Yeh screen 3-4 lines mein batao."
        result = self._ask_vision(path, q)
        self._record("see", result[:100] if result else "fail")
        return result or "❌ Screen samajh nahi aayi"

    def find_element(self, description, retries=2):
        feedback = ""
        key = str(description).lower().strip()
        for attempt in range(retries):
            if self._is_stopped():
                return {"found": False, "reason": "stopped"}
            # TURBO: element cache — screen same hai to vision call SKIP
            sh_hash = self._screen_hash()
            if key in self._elem_cache and sh_hash is not None:
                cx, cy, ch, cts = self._elem_cache[key]
                if ch == sh_hash and time.time() - cts < 30:
                    return {"found": True, "x": cx, "y": cy,
                            "label": description, "cached": True}
            # TURBO: JPEG pipeline (2x tez, aadha upload)
            if self._is_turbo():
                path = self._vision_shot("find")
            else:
                path = self.take_screenshot("find")
            if not path:
                continue
            try:
                w, h = pyautogui.size()
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 866, _e)
                w, h = 1366, 768
            if self._is_turbo():
                grid_path = path  # grid already drawn in _vision_shot
            else:
                grid_path = self._grid_overlay(path)
            q = (f'Screen par "{description}" dhoondo. Screen EXACTLY {w}x{h} pixels hai — yeh image ki asli size hai.\n'
                 'Screenshot par red grid hai — lines har 200px par, yellow numbers = pixel coordinates.\n'
                 'Grid labels padh kar element ke CENTER ke exact pixel coordinates do.\n'
                 'Reply ONLY in this JSON format (replace the placeholders with REAL values you see):\n'
                 '{"found": true, "x": <integer 0-' + str(w) + '>, "y": <integer 0-' + str(h) + '>, "label": "<element name>"}\n'
                 'Agar nahi mila: {"found": false, "reason": "nahi mila"}')
            if feedback:
                q += f"\n\nIMPORTANT CORRECTION: {feedback}"
            r = self._ask_vision(grid_path, q)
            if not r:
                continue
            try:
                txt = r.replace("```json", "").replace("```", "").strip()
                s = txt.find("{")
                e = txt.rfind("}") + 1
                if s >= 0 and e > s:
                    data = json.loads(txt[s:e])
                    if data.get("found"):
                        x = data.get("x")
                        y = data.get("y")
                        # Validation: screen ke andar hona chahiye
                        if (isinstance(x, (int, float)) and isinstance(y, (int, float))
                                and 0 <= x <= w and 0 <= y <= h):
                            self._record("find", f"{description} → ({x}, {y})")
                            if sh_hash is not None:
                                self._elem_cache[key] = (int(x), int(y), sh_hash,
                                                         time.time())
                            return data
                        # Galat coords — feedback ke saath retry
                        feedback = (f"Tumhara jawab (x={x}, y={y}) INVALID hai — "
                                    f"screen sirf {w}x{h} hai, is liye x 0-{w} aur y 0-{h} "
                                    f"ke beech hona chahiye. Grid ke yellow labels dobara "
                                    f"padho aur coordinates theek karo.")
                        print(f"[CU] Invalid coords ({x}, {y}) — feedback retry")
                        continue
                    self._record("find", f"{description} → {data.get('found')}")
                    return data
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 909, _e)
                continue
        return {"found": False, "reason": "not found"}

    # ============================================================
    # HUMAN-LIKE CURSOR — RESEARCH GRADE (5-layer simulation)
    # ============================================================
    def _bezier_point(self, p0, p1, p2, t):
        x = (1-t)**2 * p0[0] + 2*(1-t)*t*p1[0] + t**2 * p2[0]
        y = (1-t)**2 * p0[1] + 2*(1-t)*t*p1[1] + t**2 * p2[1]
        return (x, y)

    def _bezier3(self, p0, p1, p2, p3, t):
        """Cubic Bezier — 4 points, organic curves"""
        u = 1 - t
        x = u**3*p0[0] + 3*u**2*t*p1[0] + 3*u*t**2*p2[0] + t**3*p3[0]
        y = u**3*p0[1] + 3*u**2*t*p1[1] + 3*u*t**2*p2[1] + t**3*p3[1]
        return (x, y)

    def _min_jerk(self, t):
        """
        Minimum-jerk velocity profile (Flash & Hogan 1985) —
        HCI research ka gold standard. Velocity bell-shaped hoti hai:
        aaram se start, beech mein tez, aaram se ruk.
        Robotic constant-speed ke bilkul khilaf.
        """
        return 10 * t**3 - 15 * t**4 + 6 * t**5

    def _fitts_duration(self, distance, target_width=48.0):
        """
        Fitts's Law (Fitts 1954) — insaani pointing ka scientific law:
        MT = a + b * log2(2D/W)
        Door target ya chhota target = zyada waqt. Ye insaani motor
        system ki hard limit hai — is se tez nahi ja sakte bina galat ke.
        """
        if distance <= 0:
            return 0.0
        w = max(float(target_width), 1.0)
        a, b = 0.23, 0.166
        mt = a + b * math.log2(2.0 * distance / w)
        return max(0.12, min(mt, 2.5))

    def cursor_position(self):
        if not PYAUTOGUI_OK:
            return {"x": 0, "y": 0}
        x, y = pyautogui.position()
        return {"x": x, "y": y}

    def human_move(self, x, y, duration=None, target_width=48.0):
        """
        WORLD-CLASS cursor movement — 5 layers:
        1. Fitts's Law timing — duration distance+target se scientific
        2. Cubic Bezier path — 2 random control points
        3. Minimum-jerk velocity — bell-shaped (insaani motor standard)
        4. Physiological tremor — 8-12 Hz (haath ki asli vibration)
        5. Overshoot + corrective sub-movement (Woodworth 2-phase model)
        """
        if not PYAUTOGUI_OK:
            return "❌ pyautogui fail"

        start = pyautogui.position()
        sx, sy = int(start.x), int(start.y)
        ex, ey = int(x), int(y)

        if (sx, sy) == (ex, ey):
            return f"✅ Already at ({ex}, {ey})"

        dx, dy = ex - sx, ey - sy
        dist = math.sqrt(dx * dx + dy * dy)

        try:
            sw, sh = pyautogui.size()
        except Exception as _e:
            sw, sh = 1366, 768

        # Layer 1: Fitts's Law — duration auto (agar diya nahi)
        if duration is None:
            duration = self._fitts_duration(dist, target_width)

        # Layer 5: Overshoot decision — lambe moves par 25% chance
        overshoot = None
        if dist > 150 and random.random() < 0.25:
            over_amt = dist * random.uniform(0.06, 0.18)
            ox = ex + (dx / dist) * over_amt + random.uniform(-8, 8)
            oy = ey + (dy / dist) * over_amt + random.uniform(-8, 8)
            overshoot = (int(max(0, min(ox, sw - 1))),
                         int(max(0, min(oy, sh - 1))))

        # Layer 2: Cubic Bezier — perpendicular curvature
        if dist > 0:
            nx, ny = dx / dist, dy / dist
            px_, py_ = -ny, nx
        else:
            nx, ny, px_, py_ = 1, 0, 0, 1
        curve = min(dist * 0.18, 120)
        c1_off = random.uniform(-curve, curve)
        c2_off = random.uniform(-curve, curve)
        c1 = (sx + dx * 0.25 + px_ * c1_off, sy + dy * 0.25 + py_ * c1_off)
        c2 = (sx + dx * 0.75 + px_ * c2_off, sy + dy * 0.75 + py_ * c2_off)

        end_pt = overshoot if overshoot else (ex, ey)

        steps = max(12, int(duration * 90))
        step_delay = duration / steps
        t0 = time.perf_counter()

        # Layer 4: Physiological tremor — 8-12 Hz sinusoidal
        tremor_freq = random.uniform(8, 12)
        tremor_amp = random.uniform(0.3, 1.2)
        phase_x = random.uniform(0, 2 * math.pi)
        phase_y = random.uniform(0, 2 * math.pi)

        prev = (sx, sy)
        for i in range(1, steps + 1):
            if self._is_stopped():
                return "🛑 Stopped during move"
            # Layer 3: minimum-jerk progress (bell velocity)
            t = self._min_jerk(i / steps)
            bx, by = self._bezier3((sx, sy), c1, c2, end_pt, t)
            tt = time.perf_counter() - t0
            tx = math.sin(2 * math.pi * tremor_freq * tt + phase_x) * tremor_amp
            ty = math.sin(2 * math.pi * tremor_freq * tt + phase_y) * tremor_amp
            wx = random.uniform(-0.4, 0.4)
            wy = random.uniform(-0.4, 0.4)
            mx, my = int(bx + tx + wx), int(by + ty + wy)
            disp = math.hypot(mx - prev[0], my - prev[1])
            prev = (mx, my)
            try:
                with self._no_pause():
                    pyautogui.moveTo(mx, my)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            # Absolute deadline — per-step overhead self-correct hota hai, drift zero
            t0 = self._paced_sleep(t0, i, step_delay, disp)

        # Layer 5b: Corrective sub-movement — overshoot se wapas
        if overshoot:
            corr_time = random.uniform(0.08, 0.18)
            c_steps = max(4, int(corr_time * 90))
            c_delay = corr_time / c_steps
            ct0 = time.perf_counter()
            cprev = overshoot
            for i in range(1, c_steps + 1):
                if self._is_stopped():
                    return "🛑 Stopped during correction"
                t = self._min_jerk(i / c_steps)
                cx = overshoot[0] + (ex - overshoot[0]) * t
                cy = overshoot[1] + (ey - overshoot[1]) * t
                mx = int(cx + random.uniform(-0.3, 0.3))
                my = int(cy + random.uniform(-0.3, 0.3))
                cdisp = math.hypot(mx - cprev[0], my - cprev[1])
                cprev = (mx, my)
                try:
                    with self._no_pause():
                        pyautogui.moveTo(mx, my)
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
                ct0 = self._paced_sleep(ct0, i, c_delay, cdisp)

        # Exact landing
        try:
            with self._no_pause():
                pyautogui.moveTo(ex, ey)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

        self._acursor().show_at(ex, ey, 350)
        # Post-move dwell — insaan click se pehle halka rukta hai
        time.sleep(random.uniform(0.03, 0.10))

        tag = " +overshoot" if overshoot else ""
        self._record("human_move", f"({sx},{sy}) → ({ex},{ey}) {duration:.2f}s{tag}")
        return f"✅ Human-move ({ex}, {ey}) [{duration:.2f}s{tag}]"

    def move_cursor(self, x, y, smooth=True, speed="normal"):
        if speed == "turbo" or (smooth and self._is_turbo()):
            return self._turbo_move(x, y)
        if smooth:
            multipliers = {"fast": 0.6, "normal": 1.0, "slow": 1.8}
            m = multipliers.get(speed, 1.0)
            try:
                sw, sh = pyautogui.size()
            except Exception as _e:
                sw, sh = 1366, 768
            from_pos = pyautogui.position()
            dist = math.hypot(int(x) - from_pos.x, int(y) - from_pos.y)
            dur = self._fitts_duration(dist) * m
            return self.human_move(x, y, duration=dur)
        try:
            pyautogui.moveTo(int(x), int(y), duration=0.2)
            return f"✅ Move ({x}, {y})"
        except Exception as e:
            return f"❌ {e}"

    def move_relative(self, dx, dy):
        try:
            cur = pyautogui.position()
            return self.human_move(cur.x + int(dx), cur.y + int(dy))
        except Exception as e:
            return f"❌ {e}"

    # ============================================================
    # CLICK (Human-like)
    # ============================================================
    def click(self, x=None, y=None, button="left", clicks=1, human=True):
        if x is not None and y is not None and human and self._is_turbo():
            return self._turbo_click(x, y, button, clicks)
        if x is not None and y is not None and human:
            self._acursor().show_at(x, y, 700)
            self.human_move(x, y)
            time.sleep(random.uniform(0.05, 0.15))
        try:
            if clicks == 2:
                pyautogui.doubleClick(button=button)
            else:
                pyautogui.click(button=button, clicks=clicks)
            self._record("click", f"({x}, {y}) {button}")
            return f"✅ Click ({x}, {y})"
        except Exception as e:
            return f"❌ {e}"

    def double_click(self, x=None, y=None):
        return self.click(x, y, clicks=2)

    def right_click(self, x=None, y=None):
        return self.click(x, y, button="right")

    def middle_click(self, x=None, y=None):
        return self.click(x, y, button="middle")

    def hover(self, x, y, duration=0.6):
        self.human_move(x, y)
        time.sleep(duration)
        return f"✅ Hover ({x}, {y})"

    def drag(self, x1, y1, x2, y2, duration=0.7):
        """Human-like drag — bezier path + minimum-jerk velocity + tremor"""
        if not PYAUTOGUI_OK:
            return "❌"
        try:
            self.human_move(x1, y1)
            time.sleep(random.uniform(0.10, 0.20))
            pyautogui.mouseDown()
            time.sleep(random.uniform(0.06, 0.12))

            dx, dy = x2 - x1, y2 - y1
            dist = math.hypot(dx, dy)
            if dist > 0:
                px_, py_ = -dy / dist, dx / dist
            else:
                px_, py_ = 0, 1
            curve = min(dist * 0.12, 80)
            off = random.uniform(-curve, curve)
            c1 = (x1 + dx * 0.3 + px_ * off, y1 + dy * 0.3 + py_ * off)
            c2 = (x1 + dx * 0.7 + px_ * off * 0.5, y1 + dy * 0.7 + py_ * off * 0.5)

            steps = max(12, int(duration * 90))
            drag_delay = duration / steps
            t0 = time.perf_counter()
            tremor_amp = random.uniform(0.2, 0.8)
            freq = random.uniform(8, 12)
            dprev = (x1, y1)
            for i in range(1, steps + 1):
                if self._is_stopped():
                    pyautogui.mouseUp()
                    return "🛑 Stopped during drag"
                t = self._min_jerk(i / steps)
                bx, by = self._bezier3((x1, y1), c1, c2, (x2, y2), t)
                tt = time.perf_counter() - t0
                tx = math.sin(2 * math.pi * freq * tt) * tremor_amp
                ty = math.cos(2 * math.pi * freq * tt) * tremor_amp
                mx, my = int(bx + tx), int(by + ty)
                ddisp = math.hypot(mx - dprev[0], my - dprev[1])
                dprev = (mx, my)
                with self._no_pause():
                    pyautogui.moveTo(mx, my)
                t0 = self._paced_sleep(t0, i, drag_delay, ddisp)

            with self._no_pause():
                pyautogui.moveTo(int(x2), int(y2))
            time.sleep(random.uniform(0.05, 0.12))
            pyautogui.mouseUp()
            self._record("drag", f"({x1},{y1})→({x2},{y2})")
            return f"✅ Drag ({x1},{y1}) → ({x2},{y2})"
        except Exception as e:
            try:
                pyautogui.mouseUp()
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            return f"❌ Drag: {e}"

    def click_anything(self, description, retries=3, human=True, scroll_search=True):
        for attempt in range(1, retries + 1):
            if self._is_stopped():
                return "🛑 Stopped"
            print(f"[CU] Click {attempt}/{retries}: {description}")
            result = self.find_element(description)
            if result.get("found"):
                x, y = result.get("x"), result.get("y")
                if x and y:
                    self.click(int(x), int(y), human=human)
                    time.sleep(0.5)
                    label = result.get("label", description)
                    return f"✅ Clicked '{label}' ({x}, {y})"
            time.sleep(0.8)
        # Last resort: scroll kar ke dhoondo
        if scroll_search:
            print(f"[CU] Scroll-search: {description}")
            r = self.scroll_until_found(description, max_scrolls=5)
            if r.get("found") and r.get("x") and r.get("y"):
                self.click(int(r["x"]), int(r["y"]), human=human)
                time.sleep(0.5)
                return f"✅ Clicked '{description}' after scroll ({r['x']}, {r['y']})"
        return f"❌ Nahi mila: {description}"

    def double_click_anything(self, description):
        r = self.find_element(description)
        if r.get("found"):
            self.double_click(int(r["x"]), int(r["y"]))
            return f"✅ Double-click '{description}'"
        return f"❌ Nahi mila"

    def right_click_anything(self, description):
        r = self.find_element(description)
        if r.get("found"):
            self.right_click(int(r["x"]), int(r["y"]))
            return f"✅ Right-click '{description}'"
        return f"❌ Nahi mila"

    # ============================================================
    # SCROLL
    # ============================================================
    def scroll(self, amount, x=None, y=None):
        try:
            if x is not None and y is not None:
                self.human_move(x, y)
            pyautogui.scroll(int(amount))
            d = "up" if amount > 0 else "down"
            return f"✅ Scroll {d}"
        except Exception as e:
            return f"❌ {e}"

    def scroll_smooth(self, total, steps=8, delay=0.05):
        per = int(total / steps) if steps else total
        for _ in range(steps):
            if self._is_stopped():
                return "🛑"
            pyautogui.scroll(per)
            time.sleep(delay)
        return f"✅ Smooth scroll {total}"

    def scroll_until_found(self, description, max_scrolls=10, direction="down"):
        for i in range(max_scrolls):
            if self._is_stopped():
                return {"found": False, "reason": "stopped"}
            r = self.find_element(description)
            if r.get("found"):
                return {"found": True, "x": r.get("x"), "y": r.get("y"), "scrolled": i}
            amt = -3 if direction == "down" else 3
            pyautogui.scroll(amt)
            time.sleep(0.4)
        return {"found": False, "reason": f"{max_scrolls} scrolls ke baad nahi mila"}

    # ============================================================
    # KEYBOARD
    # ============================================================
    def type_text(self, text, interval=0.02):
        try:
            if self._is_turbo():
                # TURBO: lambi text clipboard paste (instant), chhoti 0-interval
                if len(text) > 20:
                    return self.paste_text(text)
                interval = 0.0
            pyautogui.write(text, interval=interval)
            self._record("type", text[:60])
            return f"✅ Typed: {text[:50]}"
        except Exception as e:
            return f"❌ {e}"

    def paste_text(self, text):
        try:
            old = ""
            try:
                old = pyperclip.paste()
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 1293, _e)
                pass
            pyperclip.copy(text)
            time.sleep(0.2)
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.3)
            try:
                pyperclip.copy(old)
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 1301, _e)
                pass
            return f"✅ Pasted: {text[:50]}"
        except Exception as e:
            return f"❌ {e}"

    def type_anywhere(self, text, field_description=None):
        if field_description:
            r = self.find_element(field_description)
            if r.get("found"):
                self.click(int(r["x"]), int(r["y"]))
                time.sleep(0.3)
            else:
                return f"❌ Field nahi mila: {field_description}"
        try:
            text.encode('ascii')
            return self.type_text(text)
        except UnicodeEncodeError:
            return self.paste_text(text)

    def press_key(self, key):
        try:
            pyautogui.press(key)
            return f"✅ Key: {key}"
        except Exception as e:
            return f"❌ {e}"

    def press_keys(self, keys, interval=0.1):
        for k in keys:
            pyautogui.press(k)
            time.sleep(interval)
        return f"✅ Pressed: {keys}"

    def hotkey(self, *keys):
        try:
            pyautogui.hotkey(*keys)
            self._record("hotkey", "+".join(keys))
            return f"✅ Hotkey: {'+'.join(keys)}"
        except Exception as e:
            return f"❌ {e}"

    def key_down(self, key):
        pyautogui.keyDown(key)
        return f"✅ Down: {key}"

    def key_up(self, key):
        pyautogui.keyUp(key)
        return f"✅ Up: {key}"

    # ============================================================
    # CLIPBOARD
    # ============================================================
    def copy(self):
        pyautogui.hotkey('ctrl', 'c'); time.sleep(0.15)
        try:
            return f"✅ Copied: {pyperclip.paste()[:100]}"
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 1357, _e)
            return "✅ Copied"

    def paste(self):
        pyautogui.hotkey('ctrl', 'v'); return "✅ Pasted"

    def cut(self):
        pyautogui.hotkey('ctrl', 'x'); return "✅ Cut"

    def select_all(self):
        pyautogui.hotkey('ctrl', 'a'); return "✅ Selected"

    def undo(self):
        pyautogui.hotkey('ctrl', 'z'); return "✅ Undo"

    def redo(self):
        pyautogui.hotkey('ctrl', 'y'); return "✅ Redo"

    def save(self):
        pyautogui.hotkey('ctrl', 's'); return "✅ Saved"

    # ============================================================
    # WINDOW
    # ============================================================
    def list_windows(self):
        if not WINDOW_OK:
            return "❌ pygetwindow nahi"
        try:
            titles = [w.title for w in gw.getAllWindows() if w.title]
            return "📋 Windows:\n" + "\n".join(f"  • {t}" for t in titles[:25])
        except Exception as e:
            return f"❌ {e}"

    def active_window(self):
        if not WINDOW_OK:
            return "❌"
        try:
            w = gw.getActiveWindow()
            return f"🎯 {w.title}" if w else "None"
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 1396, _e)
            return "None"

    def focus_window(self, title_part):
        if not WINDOW_OK:
            return "❌"
        try:
            for w in gw.getAllWindows():
                if title_part.lower() in w.title.lower():
                    w.activate()
                    time.sleep(0.4)
                    return f"✅ Focused: {w.title}"
            return f"❌ Nahi mila: {title_part}"
        except Exception as e:
            return f"❌ {e}"

    def minimize_window(self, title_part):
        if not WINDOW_OK:
            return "❌"
        try:
            for w in gw.getAllWindows():
                if title_part.lower() in w.title.lower():
                    w.minimize()
                    return f"✅ Minimized: {w.title}"
            return "❌ Nahi mila"
        except Exception as e:
            return f"❌ {e}"

    def maximize_window(self, title_part):
        if not WINDOW_OK:
            return "❌"
        try:
            for w in gw.getAllWindows():
                if title_part.lower() in w.title.lower():
                    w.maximize()
                    return f"✅ Maximized: {w.title}"
            return "❌ Nahi mila"
        except Exception as e:
            return f"❌ {e}"

    def switch_window(self):
        pyautogui.hotkey('alt', 'tab'); return "✅ Switched"

    def minimize_all(self):
        pyautogui.hotkey('win', 'd'); return "✅ Desktop"

    # ============================================================
    # VERIFY & WAIT
    # ============================================================
    def verify_change(self, before_path, description=""):
        if not PIL_OK:
            return "❌ PIL nahi"
        after_path = self.take_screenshot("verify")
        if not after_path:
            return "❌ Screenshot fail"
        try:
            img1 = Image.open(before_path)
            img2 = Image.open(after_path)
            diff = ImageChops.difference(img1, img2)
            bbox = diff.getbbox()
            if bbox:
                return f"✅ Screen changed ({description})"
            return f"⚠️ Waisa hi hai"
        except Exception as e:
            return f"❌ {e}"

    def wait_for(self, description, timeout=15, interval=2):
        start = time.time()
        while time.time() - start < timeout:
            if self._is_stopped():
                return "🛑 Stopped"
            r = self.find_element(description)
            if r.get("found"):
                return f"✅ Mila: {description} ({int(time.time()-start)}s)"
            time.sleep(interval)
        return f"⏱️ Timeout"

    def wait_seconds(self, secs):
        secs = int(secs)
        elapsed = 0
        while elapsed < secs:
            if self._is_stopped():
                return "🛑 Stopped during wait"
            chunk = min(2, secs - elapsed)
            time.sleep(chunk)
            elapsed += chunk
        return f"✅ Waited {secs}s"

    def wait_until_change(self, before_path, timeout=15):
        start = time.time()
        while time.time() - start < timeout:
            if self._is_stopped():
                return "🛑"
            after = self.take_screenshot("wuc")
            if not after:
                time.sleep(1); continue
            if not PIL_OK:
                time.sleep(1); continue
            try:
                d = ImageChops.difference(Image.open(before_path), Image.open(after))
                if d.getbbox():
                    return f"✅ Screen changed ({int(time.time()-start)}s)"
            except Exception as _e:
                if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                    _sf_log(__file__, 1498, _e)
                pass
            time.sleep(0.8)
        return "⏱️ Timeout"

    def read_screen_text(self):
        if not OCR_OK:
            return "❌ Tesseract nahi"
        path = self.take_screenshot("ocr")
        if not path:
            return "❌ Screenshot"
        try:
            img = Image.open(path)
            text = pytesseract.image_to_string(img, lang='eng')
            return text.strip()[:3000] if text else "Text nahi mila"
        except Exception as e:
            return f"❌ {e}"

    # ============================================================
    # RECORD & REPLAY — Macro System
    # ============================================================
    def start_recording(self):
        self.recording = True
        self.recorded_actions = []
        return "🔴 Recording start"

    def stop_recording(self, macro_name):
        self.recording = False
        if macro_name:
            self.macros[macro_name] = {
                "created": datetime.now().isoformat(),
                "actions": list(self.recorded_actions)
            }
            self._save_json(self.MACROS_FILE, self.macros)
        count = len(self.recorded_actions)
        self.recorded_actions = []
        return f"⏹️ Recording stop — {count} actions saved as '{macro_name}'"

    def save_macro(self, name, actions):
        self.macros[name] = {
            "created": datetime.now().isoformat(),
            "actions": actions
        }
        self._save_json(self.MACROS_FILE, self.macros)
        return f"✅ Macro saved: {name} ({len(actions)} actions)"

    def run_macro(self, name):
        if name not in self.macros:
            return f"❌ Macro nahi mila: {name}"
        actions = self.macros[name].get("actions", [])
        return self._run_action_list(actions, f"Macro: {name}")

    def list_macros(self):
        if not self.macros:
            return "Koi macro nahi."
        lines = ["📼 Macros:"]
        for name, data in self.macros.items():
            lines.append(f"  • {name} — {len(data.get('actions', []))} actions")
        return "\n".join(lines)

    def delete_macro(self, name):
        if name in self.macros:
            del self.macros[name]
            self._save_json(self.MACROS_FILE, self.macros)
            return f"✅ Deleted: {name}"
        return f"❌ Nahi mila"

    # ============================================================
    # TASK ENGINE
    # ============================================================
    def create_task(self, name, goal, steps=None):
        task = {
            "id": int(time.time() * 1000),
            "name": name,
            "goal": goal,
            "steps": steps or [],
            "status": "pending",
            "progress": 0,
            "created": datetime.now().isoformat(),
            "checkpoint": 0,
            "results": []
        }
        self.tasks["queue"].append(task)
        self._save_json(self.TASKS_FILE, self.tasks)
        return task["id"]

    def get_task(self, task_id):
        for t in self.tasks["queue"]:
            if t["id"] == task_id:
                return t
        for t in self.tasks["done"]:
            if t["id"] == task_id:
                return t
        return None

    def list_tasks(self):
        if not self.tasks["queue"] and not self.tasks["done"]:
            return "Koi task nahi."
        lines = ["📋 Tasks:"]
        lines.append(f"  Queue: {len(self.tasks['queue'])}")
        lines.append(f"  Done: {len(self.tasks['done'])}")
        for t in self.tasks["queue"][-5:]:
            lines.append(f"  • [{t['id']}] {t['name']} — {t['status']} ({t['progress']}%)")
        return "\n".join(lines)

    def run_task(self, task_id):
        task = self.get_task(task_id)
        if not task:
            return f"❌ Task nahi mila"
        if task["status"] == "running":
            return "⚠️ Pehle se chal raha hai"
        t = threading.Thread(target=self._run_task_worker, args=(task_id,), daemon=True)
        self.background_threads[task_id] = t
        t.start()
        return f"🚀 Task {task_id} started in background"

    def _run_task_worker(self, task_id):
        task = self.get_task(task_id)
        if not task:
            return
        task["status"] = "running"
        task["started"] = datetime.now().isoformat()
        self._save_json(self.TASKS_FILE, self.tasks)

        steps = task.get("steps", [])
        start_from = task.get("checkpoint", 0)

        for i in range(start_from, len(steps)):
            if self._is_stopped():
                task["status"] = "stopped"
                task["checkpoint"] = i
                self._save_json(self.TASKS_FILE, self.tasks)
                return
            step = steps[i]
            try:
                result = self._execute_step(step)
                task["results"].append({"i": i, "step": step, "result": result})
                task["checkpoint"] = i + 1
                task["progress"] = int((i + 1) / len(steps) * 100) if steps else 100
                self._save_json(self.TASKS_FILE, self.tasks)
            except Exception as e:
                task["results"].append({"i": i, "error": str(e)[:200]})
                self._save_json(self.TASKS_FILE, self.tasks)

        task["status"] = "completed"
        task["completed"] = datetime.now().isoformat()
        self.tasks["queue"] = [t for t in self.tasks["queue"] if t["id"] != task_id]
        self.tasks["done"].append(task)
        self._save_json(self.TASKS_FILE, self.tasks)

    def _execute_step(self, step):
        action = step.get("action", "")
        target = step.get("target", "")
        value = step.get("value", "")

        # Direct coordinates (grid se) — doosri vision call ki zaroorat nahi
        has_xy = step.get("x") is not None and step.get("y") is not None
        if action == "click_ui":
            try:
                from brain import ui_tree
                return ui_tree.click_ui(target)
            except Exception as e:
                return f"❌ click_ui: {e}"
        if action == "type_ui":
            try:
                from brain import ui_tree
                return ui_tree.type_ui(target, value)
            except Exception as e:
                return f"❌ type_ui: {e}"
        if action == "click":
            if has_xy:
                return self.click(int(step["x"]), int(step["y"]))
            return self.click_anything(target)
        if action == "double_click":
            if has_xy:
                return self.double_click(int(step["x"]), int(step["y"]))
            return self.double_click_anything(target)
        if action == "right_click":
            if has_xy:
                return self.right_click(int(step["x"]), int(step["y"]))
            return self.right_click_anything(target)
        if action == "type": return self.type_anywhere(value, target or None)
        if action == "press": return self.press_key(target or "enter")
        if action == "hotkey":
            keys = target.replace("+", " ").split()
            return self.hotkey(*keys)
        if action == "scroll":
            amt = -3 if "down" in target.lower() else 3
            if value:
                try:
                    amt = amt * max(1, int(value))
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
            return self.scroll(amt)
        if action == "open": return self._open_app(target)
        if action == "wait": return self.wait_seconds(int(value) if value else 2)
        if action == "wait_for": return self.wait_for(target, timeout=15)
        if action == "focus": return self.focus_window(target)
        if action == "read": return self.read_screen_text()
        if action == "see": return self.see_screen()
        if action == "macro": return self.run_macro(target)
        return f"⚠️ Unknown: {action}"

    def _open_app(self, name):
        """App kholo — vision loop ke liye"""
        name = (name or "").lower().strip()
        apps = {
            "chrome": "chrome.exe", "edge": "msedge.exe", "notepad": "notepad.exe",
            "explorer": "explorer.exe", "calculator": "calc.exe", "calc": "calc.exe",
            "cmd": "cmd.exe", "paint": "mspaint.exe", "word": "winword.exe",
            "excel": "excel.exe", "powerpoint": "powerpnt.exe",
        }
        exe = apps.get(name)
        if exe:
            try:
                subprocess.Popen([exe])
                time.sleep(1.5)
                return f"✅ Opened {name}"
            except Exception as e:
                return f"❌ {e}"
        try:
            import webbrowser
            url = name if "." in name else f"https://www.{name}.com"
            webbrowser.open(url)
            time.sleep(1.5)
            return f"✅ Opened {name} (web)"
        except Exception as e:
            return f"❌ {e}"

    # ============================================================
    # SCHEDULED TASKS
    # ============================================================
    def schedule_task(self, name, goal, steps, delay_minutes):
        run_at = datetime.now() + timedelta(minutes=int(delay_minutes))
        task_id = self.create_task(name, goal, steps)
        self.tasks["scheduled"].append({
            "id": task_id,
            "name": name,
            "run_at": run_at.isoformat(),
            "delay_min": int(delay_minutes)
        })
        self._save_json(self.TASKS_FILE, self.tasks)
        t = threading.Thread(
            target=self._scheduler_worker,
            args=(task_id, int(delay_minutes) * 60),
            daemon=True
        )
        t.start()
        return f"⏰ Task {task_id} scheduled — {delay_minutes} min baad"

    def _scheduler_worker(self, task_id, delay_secs):
        for _ in range(delay_secs):
            if self._is_stopped():
                return
            time.sleep(1)
        self.run_task(task_id)

    # ============================================================
    # PARALLEL TASKS
    # ============================================================
    def run_parallel(self, tasks):
        threads = []
        results = {}

        def _worker(i, task):
            try:
                results[i] = self._execute_step(task)
            except Exception as e:
                results[i] = f"❌ {e}"

        for i, task in enumerate(tasks):
            t = threading.Thread(target=_worker, args=(i, task), daemon=True)
            threads.append(t)
            t.start()

        for t in threads:
            t.join(timeout=120)
        return results

    # ============================================================
    # DO TASK
    # ============================================================
    def _run_action_list(self, steps, label="Task"):
        print(f"\n{'=' * 60}")
        print(f"🤖 {label}")
        print(f"{'=' * 60}")

        if self._is_stopped():
            return "🛑 Stopped"

        results = []
        success = 0
        for i, step in enumerate(steps, 1):
            if self._is_stopped():
                return f"🛑 Stopped at step {i}"
            action = step.get("action", "")
            target = step.get("target", "")
            print(f"\n[{i}/{len(steps)}] {action} → {target[:60]}")
            r = self._execute_step(step)
            print(f"   {r}")
            if "✅" in str(r):
                success += 1
            results.append({"i": i, "action": action, "result": r})
            time.sleep(0.4)
        return (
            f"🏁 Tool responses indicating success: {success}/{len(steps)}\n"
            "   External outcomes were not independently verified.\n"
            + "\n".join(
                f"  {r['i']}. {r['action']}: {r['result'][:70]}"
                for r in results
            )
        )

    # ============================================================
    # AGENTIC VISION LOOP — World-class architecture
    # OBSERVE → THINK → ACT → VERIFY → ADAPT (har step par)
    # ============================================================
    def _agent_prompt(self, goal, history, step, max_steps):
        hist_lines = []
        for h in history[-8:]:
            observation = ""
            if h.get("screen_changed") is True:
                observation = " [screen changed; goal not verified]"
            elif h.get("screen_changed") is False:
                observation = " [no screen change observed]"
            hist_lines.append(
                f"- step {h['step']}: {h['action']}({h.get('target', '')}) "
                f"→ {h['result']}{observation}"
            )
        hist = "\n".join(hist_lines) if hist_lines else "(none — pehla step)"

        # AANKHEIN v2 — UI Automation tree: exact element names+positions
        # (blueprint layer 1: "sirf pixels par bharosa kamzor hota hai")
        ui_block = ""
        try:
            from brain import ui_tree
            _uictx = ui_tree.get_ui_tree(max_depth=3, max_items=45)
            if _uictx and not _uictx.startswith("❌"):
                ui_block = ("\nUIA ELEMENTS (Windows UI Automation — EXACT "
                            "names+positions, ground truth hai):\n"
                            + _uictx + "\n")
        except Exception as _e:
            _sf_log(__file__, 0, _e)

        return f"""You are OKTIMAS — an elite autonomous computer-use agent controlling a real Windows PC.

GOAL: "{goal}"
STEP: {step} of {max_steps}
The attached screenshot shows the CURRENT screen with a red grid overlay (lines every 200px, yellow numbers = pixel coordinates).
{ui_block}
ACTIONS TAKEN SO FAR:
{hist}

Choose the SINGLE best next action. Available actions:
- click — click an element (target: short description, x/y: exact grid coordinates)
- click_ui — UIA tree se EXACT naam se click (target: element ka naam, x/y ki zaroorat nahi) — 100% accurate
- type_ui — UIA tree se EXACT field mein text (target: field ka naam, value: text) — 100% accurate
- double_click / right_click — same as click
- type — type text (target: field description, value: text)
- press — press key (target: "enter", "esc", "tab", "space"...)
- hotkey — key combo (target: "ctrl+a", "alt+tab", "ctrl+l")
- scroll — scroll (target: "down"/"up", value: clicks)
- open — open app (target: "chrome", "notepad", "explorer", "edge")
- focus — bring window to front (target: title part)
- wait — wait (value: seconds)
- wait_for — wait until element appears (target: description)
- done — goal achieved (summary: kya complete hua)

RULES:
- ONE action only. Be decisive.
- Grid labels padh kar EXACT x,y coordinates do (element ke CENTER ka).
- Agar UIA ELEMENTS tree mein exact naam mil jaye to click_ui/type_ui USE KARO — woh 100% accurate hai (naam ke hisaab se direct target). Grid coords sirf jab tree mein element na ho.
- Agar last action [NO effect] ya fail hua → DIFFERENT approach try karo.
- Bilkul same fail action dobara mat karo.
- Goal poori tarah complete ho jaye → action "done".

Reply ONLY valid JSON — replace ALL placeholders with REAL values from the screenshot:
{{"thought": "<one line plan>", "action": "<action name>", "target": "<what to act on>", "x": <pixel x>, "y": <pixel y>, "value": "<text if needed>", "done": false, "summary": ""}}
(x and y are required for click/double_click/right_click — real on-screen coordinates, NOT example values.)"""

    def _parse_decision(self, raw):
        try:
            txt = raw.replace("```json", "").replace("```", "").strip()
            # Reasoning models ke <think> blocks hatao
            import re
            txt = re.sub(r'<think>.*?</think>', '', txt, flags=re.DOTALL).strip()
            if txt.startswith('<think>'):
                idx = txt.find('{')
                if idx >= 0:
                    txt = txt[idx:]
            try:
                return json.loads(txt)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            # Balanced-brace scan — har candidate JSON try karo (last = final answer)
            depth = 0
            start = -1
            candidates = []
            for i, ch in enumerate(txt):
                if ch == '{':
                    if depth == 0:
                        start = i
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0 and start >= 0:
                        candidates.append(txt[start:i + 1])
            for cand in reversed(candidates):
                try:
                    data = json.loads(cand)
                    if isinstance(data, dict):
                        return data
                except Exception as _e:
                    continue
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return None

    def _agent_report(self, goal, history, success_count, summary="", stopped=False):
        lines = ["🏁 AGENTIC VISION LOOP REPORT:"]
        if stopped:
            lines.append("   🛑 STATUS: STOPPED BY USER")
        lines.append(f"   Goal: {goal}")
        lines.append(f"   Agent assessment: {summary or 'max steps reached'}")
        lines.append(
            f"   Tool responses indicating success: {success_count}/"
            f"{sum(1 for h in history if h['action'] != 'done')}"
        )
        checked = [h for h in history if h.get("screen_changed") is not None]
        if checked:
            changed = sum(1 for h in checked if h["screen_changed"] is True)
            lines.append(
                f"   Screen checks: {changed}/{len(checked)} changed "
                "(pixel change only; not proof the goal succeeded)"
            )
        lines.append("   Goal completion was not independently verified.")
        lines.append("")
        lines.append("   Steps:")
        for h in history:
            lines.append(f"   {h['step']}. {h['action']} → {str(h.get('result', ''))[:80]}")
        return "\n".join(lines)

    def do_task(self, goal, max_steps=20, auto_verify=True):
        """
        AGENTIC VISION LOOP — har step par:
        1. OBSERVE: screenshot + grid overlay
        2. THINK: vision LLM se agla action
        3. ACT: action execute
        4. OBSERVE: detect screen pixel changes (not goal success)
        5. ADAPT: fail ho to agli baar LLM doosra raasta try kare
        """
        print(f"\n{'=' * 60}")
        print(f"🤖 AGENTIC VISION LOOP — GOAL: {goal}")
        print(f"{'=' * 60}")

        if self._is_stopped():
            return "🛑 Stopped hai"

        history = []
        success_count = 0
        final_summary = ""
        vision_fails = 0

        for step in range(1, max_steps + 1):
            # 🛑 STOP CHECK
            if self._is_stopped():
                return (f"🛑 Loop stopped at step {step}\n" +
                        self._agent_report(goal, history, success_count, stopped=True))

            # 1. OBSERVE — screenshot + grid (TURBO: single-shot JPEG, grid inline)
            if self._is_turbo():
                path = self._vision_shot("agent")
                grid_path = path
            else:
                path = self.take_screenshot("agent")
                grid_path = self._grid_overlay(path)
            if not path:
                time.sleep(1)
                continue

            # 2. THINK — vision LLM se agla action
            raw = self._ask_vision(grid_path, self._agent_prompt(goal, history, step, max_steps), retries=1)
            if not raw:
                vision_fails += 1
                print(f"   ⚠️ Vision fail ({vision_fails}/3)")
                if vision_fails >= 3:
                    print("\n[CU] Vision 3 baar fail — text-plan fallback")
                    return self._do_task_plan_mode(goal, max_steps)
                time.sleep(1.5)
                continue
            vision_fails = 0

            decision = self._parse_decision(raw)
            if not decision:
                history.append({"step": step, "action": "think",
                                "target": "", "result": "❌ JSON parse fail"})
                continue

            thought = decision.get("thought", "")

            # DONE?
            if decision.get("done") or decision.get("action") == "done":
                final_summary = decision.get("summary") or thought or "Goal complete"
                print(f"\n[{step}/{max_steps}] ✅ DONE: {final_summary}")
                history.append({"step": step, "action": "done",
                                "target": "", "result": final_summary})
                break

            # 3. ACT
            action = decision.get("action", "")
            target = decision.get("target", "")
            value = decision.get("value", "")

            print(f"\n[{step}/{max_steps}] {action} → {target or value or ''}")
            if thought:
                print(f"   💭 {str(thought)[:100]}")

            step_def = {"action": action, "target": target, "value": value}
            x = decision.get("x")
            y = decision.get("y")
            if x is not None and y is not None:
                try:
                    xi, yi = int(x), int(y)
                    try:
                        sw, sh = pyautogui.size()
                    except Exception as _e:
                        sw, sh = 1366, 768
                    if 0 <= xi <= sw and 0 <= yi <= sh:
                        step_def["x"] = xi
                        step_def["y"] = yi
                    else:
                        print(f"   ⚠️ Coords out of bounds ({xi}, {yi}) — target se dhoondta hoon")
                except (ValueError, TypeError):
                    print(f"   ⚠️ Invalid coords ({x}, {y}) — target se dhoondta hoon")

            result = self._execute_step(step_def)
            print(f"   {result}")

            # 4. Compare pixels; this detects change, not whether the goal succeeded.
            screen_changed = None
            if auto_verify and action in ("click", "double_click", "right_click",
                                          "type", "press", "hotkey", "open", "focus"):
                time.sleep(0.15 if self._is_turbo() else 0.8)
                v = self.verify_change(path, action)
                screen_changed = "✅" in v
                if not screen_changed:
                    print(f"   ⚠️ Screen par change observe nahi hua — zoom re-locate + retry")
                    # ADAPT: zoom-locate se target precisely dobara dhoondo aur ek retry
                    if action in ("click", "double_click", "right_click") and target:
                        try:
                            fb_x, fb_y = pyautogui.size()
                        except Exception as _e:
                            fb_x, fb_y = 1366, 768
                        zoomed = self._zoom_locate(target,
                                                   step_def.get("x") or fb_x // 2,
                                                   step_def.get("y") or fb_y // 2)
                        if zoomed:
                            zx, zy = zoomed[0], zoomed[1]
                            retry_def = dict(step_def)
                            retry_def["x"], retry_def["y"] = zx, zy
                            result = self._execute_step(retry_def)
                            print(f"   🔁 Zoom-retry: {result}")
                            v2 = self.verify_change(path, action)
                            screen_changed = "✅" in v2

            ok = "✅" in str(result)
            if ok:
                success_count += 1
            history.append({
                "step": step, "action": action, "target": str(target)[:60],
                "result": str(result)[:120], "screen_changed": screen_changed
            })

            time.sleep(0.05 if self._is_turbo() else 0.4)

        if not final_summary:
            final_summary = f"Max steps ({max_steps}) reach ho gaye — goal poora nahi hua"

        return self._agent_report(goal, history, success_count, summary=final_summary)

    def _do_task_plan_mode(self, goal, max_steps=20):
        """Fallback: text-based plan (purana mode) — jab vision down ho"""
        print("\n🧠 Text-plan fallback mode...")
        try:
            from brain.universal_llm import universal_llm
            prompt = f"""You are a computer-use agent on Windows.

GOAL: "{goal}"

Actions:
- click / double_click / right_click (target: description)
- type (target: field, value: text)
- press (target: key)
- hotkey (target: "ctrl+c")
- scroll (target: "down" or "up")
- open (target: app name)
- wait (value: seconds)
- wait_for (target: description)
- focus (target: window title part)
- macro (target: macro name)

RULES:
- MAX {max_steps} steps
- Each step = ONE clear action
- After type → add "press enter" if needed
- After click → add "wait 1" if needed
- If impossible → return empty

Reply ONLY JSON:
{{
  "understood": "summary",
  "steps": [
    {{"action": "click", "target": "..."}},
    {{"action": "type", "target": "...", "value": "..."}},
    {{"action": "press", "target": "enter"}}
  ]
}}"""
            plan = universal_llm.ask(prompt)
        except Exception as e:
            return f"❌ Plan error: {e}"

        if not plan or not plan.get("steps"):
            return "❌ Plan nahi bana"

        steps = plan["steps"][:max_steps]
        print(f"\n📋 Plan: {len(steps)} steps")

        return self._run_action_list(steps, label=f"GOAL: {goal}")

    # ============================================================
    # STATUS
    # ============================================================
    def get_log(self, last=20):
        if not self.log:
            return "Koi log nahi."
        lines = ["📋 Recent:"]
        for e in self.log[-last:]:
            lines.append(f"  [{e['t']}] {e['a']}: {e['d']}")
        return "\n".join(lines)

    def get_cursor_info(self):
        p = self.cursor_position()
        try:
            w, h = pyautogui.size()
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 2142, _e)
            w, h = 0, 0
        mons = len(self.get_monitors())
        return f"🖱️ Cursor: ({p['x']}, {p['y']}) | Screen: {w}x{h} | Monitors: {mons}"

    def get_status(self):
        cache_hits = sum(1 for v in self._elem_cache.values())
        fg = "browser/social" if self._fg_is_browser() else "local"
        eff = "turbo" if self._is_turbo() else "human"
        return (
            f"🖥️ Computer Use Status:\n"
            f"   Cursor: {self.cursor_position()}\n"
            f"   Monitors: {len(self.get_monitors())}\n"
            f"   Active Window: {self.active_window()}\n"
            f"   ⚡ Speed: {self.speed_mode} (abhi effective: {eff} — "
            f"foreground {fg})\n"
            f"   🧠 Element cache: {cache_hits} cached targets\n"
            f"   🖤 Agent cursor: {'24h LIVE' if getattr(self._acursor(), '_persistent', False) else 'flash'}\n"
            f"   Log entries: {len(self.log)}\n"
            f"   Macros: {len(self.macros)}\n"
            f"   Tasks: {len(self.tasks['queue'])} queued, {len(self.tasks['done'])} done"
        )


# Global
computer_use = ComputerUse()