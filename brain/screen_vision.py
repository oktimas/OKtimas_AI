"""
OKTIMAS SCREEN VISION v7.0 — TOP LEVEL
OpenRouter (Primary) + Groq (Fallback) + OCR (Last)
"""
import os
import time
import json
import base64
from datetime import datetime
from brain.key_manager import key_manager

# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


try:
    from PIL import Image
    import pyautogui
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False
    print("[Vision] Run: pip install Pillow pyautogui")

try:
    import pytesseract
    for p in [r"C:\Program Files\Tesseract-OCR\tesseract.exe",
              r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"]:
        if os.path.exists(p):
            pytesseract.pytesseract.tesseract_cmd = p
            break
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


# ============ LIVE SCREEN ENGINE (mss fast capture — 24/7 capable) ============
try:
    import mss as _mss
    _MSS_AVAILABLE = True
except Exception:
    _MSS_AVAILABLE = False


class ScreenVision:
    def __init__(self):
        self.screenshot_dir = "screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
        # Live-screen state
        self._live_active = False
        self._live_last_frame = None        # latest PIL Image
        self._live_last_capture_ts = 0.0
        self._live_monitors_active = []     # per-monitor "what's on screen" summaries
        print("[Vision] Top Level Ready — OpenRouter + Groq + OCR + LIVE SCREEN")

    # ---------- FAST CAPTURE CORE (mss, ~30fps, DPI-aware) ----------
    def _capture_fast(self):
        """Capture full virtual screen via mss (fast, works over RDP/games).
        Falls back to pyautogui if mss unavailable."""
        if _MSS_AVAILABLE:
            try:
                import mss.base as _mss_base  # noqa: F401
                with _mss.mss() as sct:
                    # monitor 0 = poora virtual screen (sab monitors)
                    raw = sct.grab(sct.monitors[0])
                    from PIL import Image
                    return Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")
            except Exception as _e:
                print(f"[Vision] mss capture fallback: {_e}")
        img = pyautogui.screenshot()
        return img

    # ---------- LIVE SCREEN (24/7 continuous watching) ----------
    def start_live_screen(self, fps=2):
        """Live screen mode ON karo — background thread har second screen
        capture karta rehta hai (fps frames/sec). 24/7 chal sakta hai."""
        if self._live_active:
            return "Live screen already running."
        import threading as _threading
        self._live_active = True
        self._live_fps = max(1, int(fps))

        def _loop():
            interval = 1.0 / self._live_fps
            while self._live_active:
                try:
                    self._live_last_frame = self._capture_fast()
                    self._live_last_capture_ts = time.time()
                except Exception:
                    pass
                time.sleep(interval)

        self._live_thread = _threading.Thread(target=_loop, daemon=True,
                                              name="oktimas-live-screen")
        self._live_thread.start()
        print(f"[Vision] LIVE SCREEN ON ({self._live_fps} fps, 24/7)")
        return f"Live screen ON — {self._live_fps} fps continuous capture."

    def stop_live_screen(self):
        """Live screen mode band karo."""
        self._live_active = False
        print("[Vision] LIVE SCREEN OFF")
        return "Live screen stopped."

    def live_status(self):
        """Live screen status report."""
        age = round(time.time() - self._live_last_capture_ts, 2) if self._live_last_capture_ts else None
        return {
            "active": self._live_active,
            "fps": getattr(self, "_live_fps", None),
            "last_frame_age_seconds": age,
            "frame_ready": self._live_last_frame is not None,
        }

    def see_live_screen(self, question="Abhi screen par kya dikh raha hai?"):
        """AGENT ABHI KA LIVE SCREEN DEKHE — screenshot-file skip, direct
        latest frame (live capture ya fresh mss grab) AI vision ko bhejta hai.
        Ye 'abhi ka screen' hai — 1 second purana se bhi fresh."""
        # Prefer live thread frame if fresh (<3s), warna fresh grab
        frame = None
        if self._live_last_frame is not None and (time.time() - self._live_last_capture_ts) < 3.0:
            frame = self._live_last_frame
        else:
            frame = self._capture_fast()
            self._live_last_frame = frame
            self._live_last_capture_ts = time.time()
        # Save frame (overwrite ek hi live file — disk full nahi hoga)
        path = os.path.join(self.screenshot_dir, "live_screen_now.png")
        try:
            frame.save(path)
        except Exception as e:
            print(f"[Vision] Live frame save error: {e}")
            return None
        return self._ask_vision(path, question)

    def watch_screen_forever(self, interval_seconds=30, max_cycles=None):
        """24/7 monitoring: har interval par screen dekho aur summary rakho.
        max_cycles=None => infinite (24/7 mode)."""
        import threading as _threading

        def _watch_loop():
            cycle = 0
            while max_cycles is None or cycle < max_cycles:
                try:
                    desc = self.see_live_screen(
                        "Screen ka 1-line quick summary do (kya app open hai, kya chal raha hai)")
                    self._live_monitors_active.append(
                        {"ts": datetime.now().strftime("%H:%M:%S"), "summary": desc})
                    # sirf last 50 rakhein — memory/disk safe
                    if len(self._live_monitors_active) > 50:
                        self._live_monitors_active = self._live_monitors_active[-50:]
                except Exception:
                    pass
                cycle += 1
                time.sleep(interval_seconds)

        t = _threading.Thread(target=_watch_loop, daemon=True,
                              name="oktimas-screen-watcher")
        t.start()
        return f"24/7 screen watcher ON — har {interval_seconds}s par check."

    def get_watch_history(self):
        """Screen watcher ki recent summaries."""
        return list(self._live_monitors_active)

    # ---------- LEGACY SINGLE SCREENSHOT ----------
    def take_screenshot(self, filename=None):
        if not PIL_AVAILABLE:
            return None
        if filename is None:
            filename = f"screen_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = os.path.join(self.screenshot_dir, filename)
        try:
            img = self._capture_fast()
            img.save(path)
            return path
        except Exception as e:
            print(f"[Vision] Screenshot error: {e}")
            return None

    def _encode_b64(self, image_path):
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    # ============================================================
    # PRIMARY: OPENROUTER VISION
    # ============================================================
    def _openrouter_vision(self, image_path, question):
        key = key_manager.get_key("OPENROUTER")
        if not key:
            return None
        try:
            import requests
            b64 = self._encode_b64(image_path)
            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://oktimas.ai",
                "X-Title": "OKTIMAS"
            }
            for model in [
                "inclusionai/ling-3.0-flash-vl:free",
                "google/gemma-4-26b-a4b-it:free",
                "nvidia/nemotron-nano-12b-v2-vl:free",
                "qwen/qwen-2.5-vl-72b-instruct:free",
            ]:
                try:
                    print(f"[Vision/OR] {model}")
                    res = requests.post(url, headers=headers, json={
                        "model": model,
                        "messages": [{"role": "user", "content": [
                            {"type": "text", "text": question},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
                        ]}]
                    }, timeout=45)
                    print(f"[Vision/OR] HTTP {res.status_code}")
                    if res.status_code == 200:
                        return res.json()['choices'][0]['message']['content'].strip()
                    elif res.status_code == 429:
                        break
                except Exception as e:
                    print(f"[Vision/OR] {str(e)[:120]}")
                    continue
        except Exception as e:
            print(f"[Vision/OR] {e}")
        return None

    # ============================================================
    # FALLBACK: GROQ VISION
    # ============================================================
    def _groq_vision(self, image_path, question):
        key = key_manager.get_key("GROQ")
        if not key:
            return None
        try:
            import requests
            b64 = self._encode_b64(image_path)
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

            for model in [
                "meta-llama/llama-4-scout-17b-16e-instruct",
                "meta-llama/llama-4-maverick-17b-128e-instruct",
            ]:
                try:
                    print(f"[Vision/Groq] {model}")
                    res = requests.post(url, headers=headers, json={
                        "model": model,
                        "messages": [{"role": "user", "content": [
                            {"type": "text", "text": question},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
                        ]}],
                        "temperature": 0.1,
                        "max_tokens": 500
                    }, timeout=45)
                    print(f"[Vision/Groq] HTTP {res.status_code}")
                    if res.status_code == 200:
                        return res.json()['choices'][0]['message']['content'].strip()
                    elif res.status_code == 429:
                        key_manager.mark_failed("GROQ", key, 30)
                        break
                    elif res.status_code == 404:
                        continue
                except Exception as e:
                    print(f"[Vision/Groq] {str(e)[:120]}")
                    continue
        except Exception as e:
            print(f"[Vision/Groq] {e}")
        return None

    # ============================================================
    # LAST RESORT: OCR
    # ============================================================
    def _ocr_read(self, image_path):
        if not OCR_AVAILABLE:
            return None
        try:
            img = Image.open(image_path)
            return pytesseract.image_to_string(img, lang='eng').strip()
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 152, _e)
            return None

    # ============================================================
    # GEMINI VISION (most reliable — direct Google API)
    # ============================================================
    def _gemini_vision(self, image_path, question):
        try:
            import requests
        except Exception:
            return None
        keys = (key_manager.keys.get("GEMINI") or [])
        for key in keys:
            try:
                b64 = self._encode_b64(image_path)
                url = ("https://generativelanguage.googleapis.com/v1beta/models/"
                       "gemini-2.0-flash:generateContent?key=" + key)
                res = requests.post(url, json={
                    "contents": [{"parts": [
                        {"text": question},
                        {"inline_data": {"mime_type": "image/png", "data": b64}}
                    ]}]
                }, timeout=45)
                print(f"[Vision/Gemini] HTTP {res.status_code}")
                if res.status_code == 200:
                    return res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                elif res.status_code == 429:
                    key_manager.mark_failed("GEMINI", key, 30)
                    continue
            except Exception as e:
                print(f"[Vision/Gemini] {str(e)[:120]}")
                continue
        return None

    # ============================================================
    # MAIN: Multi-provider ask
    # ============================================================
    def _ask_vision(self, image_path, question):
        print("[Vision] Trying Gemini Vision...")
        result = self._gemini_vision(image_path, question)
        if result:
            print("[Vision] Gemini worked!")
            return result
        print("[Vision] Trying OpenRouter Vision...")
        result = self._openrouter_vision(image_path, question)
        if result:
            print("[Vision] OpenRouter worked!")
            return result

        print("[Vision] Trying Groq Vision...")
        result = self._groq_vision(image_path, question)
        if result:
            print("[Vision] Groq worked!")
            return result

        print("[Vision] Trying OCR...")
        result = self._ocr_read(image_path)
        if result:
            print("[Vision] OCR worked!")
            return result

        return None

    # ============================================================
    # PUBLIC API
    # ============================================================
    def describe_screen(self):
        path = self.take_screenshot()
        if not path:
            return "Screenshot nahi liya"
        q = ("Yeh screenshot dekho. Roman Urdu mein 3-4 line mein batao "
             "screen par kya hai — kaunsa app khula hai, kya buttons nazar aa rahe hain.")
        result = self._ask_vision(path, q)
        return result or "Screen describe nahi ho saka"

    def find_element(self, description):
        path = self.take_screenshot()
        if not path:
            return {"found": False, "reason": "screenshot failed"}
        try:
            width, height = pyautogui.size()
        except Exception as _e:
            if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
                _sf_log(__file__, 197, _e)
            width, height = 1366, 768

        q = f"""Yeh screenshot dekho. Isme "{description}" dhoondo.

Screen size: {width} x {height} pixels.
Sirf JSON reply do:
{{"found": true, "x": 500, "y": 300, "label": "naam"}}
Agar nahi mila:
{{"found": false, "reason": "nahi mila"}}
Reply:"""

        response = self._ask_vision(path, q)
        if not response:
            return {"found": False, "reason": "all providers failed"}
        try:
            text = response.strip().replace("```json", "").replace("```", "").strip()
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
        except Exception as e:
            print(f"[Vision] Parse error: {e}")
        return {"found": False, "reason": "parse failed"}

    def read_text(self):
        path = self.take_screenshot()
        if not path:
            return "Screenshot failed"
        return self._ocr_read(path) or "Text nahi mila"


screen_vision = ScreenVision()