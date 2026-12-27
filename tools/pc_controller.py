"""
OKtimas Master PC Controller - Top Level v2.0
Mouse + Keyboard + Screen — 100% Control
"""
import pyautogui
import time
import os
from brain.screen_vision import screen_vision

# Safety: mouse corner par le jao toh emergency stop
pyautogui.FAILSAFE = True
# Speed v100: 0.3s pause har action ke baad insan-level slow tha —
# ab 0.05 (6x tez). Smooth motion research-grade cursor module deta hai.
pyautogui.PAUSE = 0.05


class MasterController:
    """Poore laptop ka control — mouse, keyboard, sab."""

    def __init__(self):
        self.screen_w, self.screen_h = pyautogui.size()
        print(f"[PC Control] Ready | Screen: {self.screen_w}x{self.screen_h}")

    # ============ VISION GUIDED ACTIONS ============
    def vision_click(self, description):
        """AI Vision se element dhoond kar click karein."""
        print(f"[PC Control] Vision seeking: {description}")
        result = screen_vision.find_element(description)
        if result.get("found"):
            x, y = result["x"], result["y"]
            self.move_mouse(x, y, duration=0.5)
            self.click(x, y)
            return f"Found and clicked '{description}' at ({x}, {y})"
        return f"Failed to find '{description}': {result.get('reason')}"

    def vision_type(self, description, text, then_enter=True):
        """Input field dhoondo aur type karo."""
        print(f"[PC Control] Vision seeking input: {description}")
        result = screen_vision.find_element(description)
        if result.get("found"):
            x, y = result["x"], result["y"]
            self.click(x, y)
            time.sleep(0.2)
            self.type_text(text)
            if then_enter:
                pyautogui.press('enter')
            return f"Typed in '{description}' at ({x}, {y})"
        return f"Failed to find input '{description}': {result.get('reason')}"

    # ============ MOUSE ============
    def move_mouse(self, x, y, duration=0.3):
        pyautogui.moveTo(x, y, duration=duration)
        return f"Mouse moved to ({x}, {y})"

    def move_relative(self, dx, dy, duration=0.3):
        pyautogui.moveRel(dx, dy, duration=duration)
        return f"Mouse moved by ({dx}, {dy})"

    def click(self, x=None, y=None, button="left"):
        if x is not None and y is not None:
            pyautogui.click(x, y, button=button)
        else:
            pyautogui.click(button=button)
        return f"Clicked {button} at ({x}, {y})"

    def double_click(self, x=None, y=None):
        if x is not None and y is not None:
            pyautogui.doubleClick(x, y)
        else:
            pyautogui.doubleClick()
        return f"Double clicked at ({x}, {y})"

    def right_click(self, x=None, y=None):
        return self.click(x, y, button="right")

    def click_center(self):
        """Screen ke beech mein click."""
        self.click(self.screen_w // 2, self.screen_h // 2)
        return "Clicked center"

    def drag(self, start_x, start_y, end_x, end_y, duration=0.5):
        pyautogui.moveTo(start_x, start_y)
        pyautogui.drag(end_x - start_x, end_y - start_y, duration=duration)
        return f"Dragged from ({start_x},{start_y}) to ({end_x},{end_y})"

    def scroll(self, amount, x=None, y=None):
        if x is not None and y is not None:
            pyautogui.scroll(amount, x, y)
        else:
            pyautogui.scroll(amount)
        direction = "up" if amount > 0 else "down"
        return f"Scrolled {direction} by {abs(amount)}"

    def get_mouse_position(self):
        x, y = pyautogui.position()
        return {"x": x, "y": y}

    # ============ KEYBOARD ============
    def type_text(self, text, interval=0.02):
        """Text type karein — English, Urdu, Arabic sab."""
        try:
            pyautogui.write(text, interval=interval)
            return f"Typed: {text[:50]}"
        except Exception as e:
            # Non-ASCII ke liye clipboard method
            try:
                import pyperclip
                old = pyperclip.paste()
                pyperclip.copy(text)
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(0.2)
                pyperclip.copy(old)
                return f"Typed (paste): {text[:50]}"
            except Exception as e2:
                return f"Type error: {e2}"

    def press_key(self, key):
        """Key dabayein — enter, space, tab, esc, etc."""
        pyautogui.press(key)
        return f"Pressed: {key}"

    def press_keys(self, keys, interval=0.1):
        """Kai keys ek ke baad ek."""
        for k in keys:
            pyautogui.press(k)
            time.sleep(interval)
        return f"Pressed: {keys}"

    def hotkey(self, *keys):
        """Shortcut chalayein — Ctrl+C, Ctrl+V, Alt+Tab, etc."""
        pyautogui.hotkey(*keys)
        return f"Hotkey: {'+'.join(keys)}"

    def key_down(self, key):
        pyautogui.keyDown(key)
        return f"Key down: {key}"

    def key_up(self, key):
        pyautogui.keyUp(key)
        return f"Key up: {key}"

    # ============ SCREEN INFO ============
    def get_screen_size(self):
        return {"width": self.screen_w, "height": self.screen_h}

    def screenshot(self, filename=None):
        if filename is None:
            filename = f"screenshot_{time.strftime('%Y%m%d_%H%M%S')}.png"
        os.makedirs("screenshots", exist_ok=True)
        path = os.path.join("screenshots", filename)
        pyautogui.screenshot(path)
        return path

    # ============ LIVE SCREEN STREAM (v2: continuous viewing) ============
    _LIVE_FPS = 4
    _LIVE_QUANTUM = 40  # pixel-change threshold (0-255) to emit a frame

    def live_stream_start(self, fps=None):
        """Continuous live screen capture thread — sirf ek shot nahi,
        lagatar dekhta hai. Har frame JPEG base64 emit hota hai jab screen
        change ho. Returns dict with status + viewer handle."""
        import threading
        try:
            from PIL import ImageGrab
        except Exception:
            return {"ok": False, "error": "PIL/ImageGrab not available"}
        if getattr(self, "_live_thread", None) and self._live_thread.is_alive():
            return {"ok": True, "status": "already_running"}
        self._live_stop = threading.Event()
        self._live_fps = max(1, min(int(fps or self._LIVE_FPS), 15))
        self._live_frame = None
        self._live_seq = 0
        self._live_t0 = time.time()
        self._live_quantum = self._LIVE_QUANTUM

        def _loop():
            import base64
            import io
            delay = 1.0 / self._live_fps
            while not self._live_stop.is_set():
                try:
                    img = ImageGrab.grab()
                    img.thumbnail((1280, 800))
                    prev = self._live_frame
                    changed = prev is None
                    if prev is not None:
                        # cheap diff: sample pixels
                        a = prev["im"].tobytes()
                        b = img.tobytes()
                        if len(a) == len(b):
                            step = max(1, len(b) // 20000)
                            diff = sum(1 for i in range(0, len(b), step)
                                       if abs(a[i] - b[i]) > self._live_quantum)
                            changed = diff > 20
                    if changed:
                        buf = io.BytesIO()
                        img.save(buf, "JPEG", quality=60)
                        self._live_frame = {"im": img,
                                            "b64": base64.b64encode(buf.getvalue()).decode(),
                                            "ts": time.time(),
                                            "seq": self._live_seq + 1}
                        self._live_seq += 1
                except Exception:
                    pass
                self._live_stop.wait(delay)

        self._live_thread = threading.Thread(target=_loop, daemon=True,
                                             name="oktimas_live_screen")
        self._live_thread.start()
        return {"ok": True, "status": "started", "fps": self._live_fps}

    def live_stream_stop(self):
        if getattr(self, "_live_stop", None):
            self._live_stop.set()
        return {"ok": True, "status": "stopped"}

    def live_stream_status(self):
        th = getattr(self, "_live_thread", None)
        alive = bool(th and th.is_alive())
        return {"ok": True, "running": alive,
                "fps": getattr(self, "_live_fps", 0) if alive else 0,
                "seq": getattr(self, "_live_seq", 0),
                "uptime_s": round(time.time() - getattr(self, "_live_t0", time.time()), 1) if alive else 0}

    def live_stream_frame(self):
        """Latest live frame (base64 JPEG). None if stream not running."""
        f = getattr(self, "_live_frame", None)
        if not f:
            return {"ok": False, "running": False}
        return {"ok": True, "running": True, "b64": f["b64"],
                "seq": f["seq"], "ts": f["ts"]}

    def live_watch_describe(self):
        """AI-view: current live frame described as image for the agent
        (returns PNG bytes path so agent 'sees' the screen right now)."""
        f = getattr(self, "_live_frame", None)
        if not f:
            self.live_stream_start()
            time.sleep(0.7)
            f = getattr(self, "_live_frame", None)
            if not f:
                return "Live stream abhi shuru ho raha hai..."
        os.makedirs("screenshots", exist_ok=True)
        p = os.path.join("screenshots", "live_now.png")
        f["im"].save(p)
        return p

    def find_on_screen(self, image_path, confidence=0.8):
        """Screen par image dhoondein."""
        try:
            loc = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if loc:
                return {
                    "left": loc.left, "top": loc.top,
                    "center_x": loc.left + loc.width // 2,
                    "center_y": loc.top + loc.height // 2
                }
            return None
        except Exception as e:
            return f"Error: {e}"

    # ============ SMART ACTIONS ============
    def smart_type(self, text, then_enter=False):
        """Type + optional Enter."""
        self.type_text(text)
        if then_enter:
            time.sleep(0.2)
            pyautogui.press('enter')
        return f"Typed: {text[:40]}{'... + Enter' if then_enter else ''}"

    def select_all(self):
        pyautogui.hotkey('ctrl', 'a')
        return "Selected all"

    def copy(self):
        pyautogui.hotkey('ctrl', 'c')
        return "Copied"

    def paste(self):
        pyautogui.hotkey('ctrl', 'v')
        return "Pasted"

    def cut(self):
        pyautogui.hotkey('ctrl', 'x')
        return "Cut"

    def undo(self):
        pyautogui.hotkey('ctrl', 'z')
        return "Undo"

    def redo(self):
        pyautogui.hotkey('ctrl', 'y')
        return "Redo"

    def save(self):
        pyautogui.hotkey('ctrl', 's')
        return "Saved"

    def new_tab(self):
        pyautogui.hotkey('ctrl', 't')
        return "New tab"

    def close_tab(self):
        pyautogui.hotkey('ctrl', 'w')
        return "Tab closed"

    def switch_window(self):
        pyautogui.hotkey('alt', 'tab')
        return "Switched window"

    def minimize_all(self):
        pyautogui.hotkey('win', 'd')
        return "Minimized all"


# Global instance
controller = MasterController()


# ============ MAIN COMMAND EXECUTOR ============
def execute_command(command_type, data=None):
    """
    AI ke intent ko execute karein.
    command_type: click, type, press, hotkey, scroll, move, drag, etc.
    """
    data = data or {}
    try:
        if command_type == "vision_click":
            return controller.vision_click(data.get("description"))
        elif command_type == "vision_type":
            return controller.vision_type(data.get("description"), data.get("text"), data.get("enter", True))
        elif command_type == "click":
            return controller.click(data.get("x"), data.get("y"), data.get("button", "left"))
        elif command_type == "double_click":
            return controller.double_click(data.get("x"), data.get("y"))
        elif command_type == "right_click":
            return controller.right_click(data.get("x"), data.get("y"))
        elif command_type == "type":
            text = data.get("text", "")
            enter = data.get("enter", False)
            return controller.smart_type(text, then_enter=enter)
        elif command_type == "press":
            return controller.press_key(data.get("key", "enter"))
        elif command_type == "hotkey":
            keys = data.get("keys", [])
            return controller.hotkey(*keys)
        elif command_type == "scroll":
            return controller.scroll(data.get("amount", 0))
        elif command_type == "move":
            return controller.move_mouse(data.get("x", 0), data.get("y", 0))
        elif command_type == "drag":
            return controller.drag(
                data.get("x1", 0), data.get("y1", 0),
                data.get("x2", 0), data.get("y2", 0)
            )
        elif command_type == "screenshot":
            return controller.screenshot()
        elif command_type == "live_start":
            return controller.live_stream_start(data.get("fps"))
        elif command_type == "live_stop":
            return controller.live_stream_stop()
        elif command_type == "live_status":
            return controller.live_stream_status()
        elif command_type == "live_frame":
            return controller.live_stream_frame()
        elif command_type == "live_watch":
            return controller.live_watch_describe()
        elif command_type == "copy":
            return controller.copy()
        elif command_type == "paste":
            return controller.paste()
        elif command_type == "select_all":
            return controller.select_all()
        elif command_type == "save":
            return controller.save()
        elif command_type == "new_tab":
            return controller.new_tab()
        elif command_type == "close_tab":
            return controller.close_tab()
        elif command_type == "switch_window":
            return controller.switch_window()
        elif command_type == "minimize_all":
            return controller.minimize_all()
        elif command_type == "mouse_position":
            return controller.get_mouse_position()
        elif command_type == "screen_size":
            return controller.get_screen_size()
        else:
            return f"Unknown command: {command_type}"
    except Exception as e:
        return f"Error executing {command_type}: {e}"