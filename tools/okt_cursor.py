# -*- coding: utf-8 -*-
"""
OKTIMAS CURSOR CONTROLLER v2.0 — Apna dedicated cursor jo har kaam mein
fully control kar sake. Human-like movement, vision-based element detection,
aur robust error recovery.

Features:
  - Bezier curve mouse movement (human-like, undetectable)
  - Left/right/middle click, double-click, drag-drop
  - Smart scroll (vertical + horizontal)
  - Human-like typing with variable speed
  - Keyboard shortcuts / hotkeys
  - Vision-based element localization (click by text/description)
  - Auto wait for element to appear
  - Error recovery with retry
  - Screenshot capture for debugging
"""

import os
import sys
import time
import random
import math
from datetime import datetime

# ─── Dependencies (lazy on purpose) ─────────────────────────────────────────
# pyautogui and the vision stack are heavy: importing them at module level made
# the whole tool registry pay their cost at startup (measured: ~99 s of a 165 s
# `import brain.tool_registry`).  They now load on first use, and a missing
# package fails at the call instead of killing the process at import time.
class _LazyModule:
    """Import-on-first-use proxy with an optional one-time setup hook."""

    def __init__(self, name, setup=None, hint=""):
        self._name = name
        self._setup = setup
        self._hint = hint or ("pip install " + name)
        self._mod = None

    def _load(self):
        if self._mod is None:
            try:
                self._mod = __import__(self._name)
            except ImportError as exc:
                raise RuntimeError("%s not installed — %s" % (self._name, self._hint)) from exc
            if self._setup is not None:
                self._setup(self._mod)
        return self._mod

    def __getattr__(self, item):
        return getattr(self._load(), item)

    def available(self):
        try:
            self._load()
            return True
        except Exception:
            return False


def _configure_pyautogui(pg):
    pg.FAILSAFE = False
    pg.PAUSE = 0.05  # fast automation


pyautogui = _LazyModule("pyautogui", _configure_pyautogui, "pip install pyautogui")


def pillow_available():
    """True when Pillow (needed for screenshots) can be imported."""
    try:
        import PIL  # noqa: F401
        return True
    except Exception:
        return False


def _make_vision():
    """Build the vision helper, or None when the vision stack is unavailable."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from brain.screen_vision import ScreenVision
        return ScreenVision()
    except Exception:
        return None


def vision_available():
    """True when the optional vision stack can be imported."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from brain.screen_vision import ScreenVision  # noqa: F401
        return True
    except Exception:
        return False


class OktimasCursor:
    """OKTIMAS ka apna cursor controller."""

    def __init__(self):
        self.screen_w, self.screen_h = pyautogui.size()
        self.default_duration = 0.3
        self.vision = _make_vision()
        self.last_pos = pyautogui.position()
        self.action_log = []
        print(f"[Cursor] OKTIMAS Cursor Ready — Screen: {self.screen_w}x{self.screen_h}")

    # ── Logging ──────────────────────────────────────────────────────────────
    def _log(self, action, detail=""):
        entry = {"ts": datetime.now().isoformat(timespec="milliseconds"),
                 "action": action, "detail": detail,
                 "pos": pyautogui.position()}
        self.action_log.append(entry)
        if len(self.action_log) > 500:
            self.action_log = self.action_log[-500:]

    # ── Human-like mouse movement (Bezier curve) ─────────────────────────────
    def _bezier_points(self, start, end, num_points=30):
        """Generate smooth human-like movement path using quadratic Bezier."""
        x0, y0 = start
        x1, y1 = end
        # Random control point for natural curve
        cx = (x0 + x1) / 2 + random.uniform(-80, 80)
        cy = (y0 + y1) / 2 + random.uniform(-80, 80)
        points = []
        for i in range(num_points + 1):
            t = i / num_points
            x = (1-t)**2 * x0 + 2*(1-t)*t * cx + t**2 * x1
            y = (1-t)**2 * y0 + 2*(1-t)*t * cy + t**2 * y1
            points.append((x, y))
        return points

    def move_to(self, x, y, duration=None, human_like=True):
        """Move cursor to (x, y). human_like uses Bezier curves."""
        x = max(0, min(x, self.screen_w - 1))
        y = max(0, min(y, self.screen_h - 1))
        duration = duration if duration is not None else self.default_duration
        try:
            if human_like:
                start = pyautogui.position()
                points = self._bezier_points(start, (x, y))
                step_dur = duration / len(points)
                for px, py in points:
                    pyautogui.moveTo(px, py, duration=step_dur)
            else:
                pyautogui.moveTo(x, y, duration=duration)
            self.last_pos = (x, y)
            self._log("move_to", f"({x}, {y})")
            return True
        except Exception as e:
            self._log("move_to_FAIL", str(e))
            return False

    def get_position(self):
        """Return current cursor position (x, y)."""
        return pyautogui.position()

    # ── Click operations ─────────────────────────────────────────────────────
    def click(self, x=None, y=None, button="left", clicks=1, interval=0.1):
        """Click at position. If x/y is None, clicks current position."""
        try:
            if x is not None and y is not None:
                self.move_to(x, y)
                time.sleep(0.05)
            pyautogui.click(button=button, clicks=clicks, interval=interval)
            self._log("click", f"btn={button} clicks={clicks}")
            return True
        except Exception as e:
            self._log("click_FAIL", str(e))
            return False

    def double_click(self, x=None, y=None):
        return self.click(x, y, clicks=2, interval=0.1)

    def right_click(self, x=None, y=None):
        return self.click(x, y, button="right")

    def middle_click(self, x=None, y=None):
        return self.click(x, y, button="middle")

    # ── Drag and drop ────────────────────────────────────────────────────────
    def drag_to(self, x, y, duration=0.5, button="left"):
        """Drag from current position to (x, y)."""
        try:
            pyautogui.dragTo(x, y, duration=duration, button=button)
            self._log("drag_to", f"to ({x}, {y})")
            return True
        except Exception as e:
            self._log("drag_FAIL", str(e))
            return False

    def drag_from_to(self, x1, y1, x2, y2, duration=0.5, button="left"):
        self.move_to(x1, y1)
        time.sleep(0.05)
        return self.drag_to(x2, y2, duration, button)

    # ── Scroll ───────────────────────────────────────────────────────────────
    def scroll(self, clicks=3, direction="down", x=None, y=None):
        """Scroll. direction: 'up' or 'down'. clicks = scroll amount."""
        try:
            if x is not None and y is not None:
                self.move_to(x, y)
            amount = clicks if direction == "down" else -clicks
            pyautogui.scroll(amount)
            self._log("scroll", f"{direction} {clicks}")
            return True
        except Exception as e:
            self._log("scroll_FAIL", str(e))
            return False

    def scroll_horizontal(self, clicks=3, direction="right", x=None, y=None):
        try:
            if x is not None and y is not None:
                self.move_to(x, y)
            amount = clicks if direction == "right" else -clicks
            pyautogui.hscroll(amount)
            self._log("hscroll", f"{direction} {clicks}")
            return True
        except Exception as e:
            return False

    # ── Typing ───────────────────────────────────────────────────────────────
    def type_text(self, text, interval=0.02, human_like=True):
        """Type text with optional human-like variable speed."""
        try:
            if human_like:
                for char in text:
                    char_interval = interval * random.uniform(0.5, 1.8)
                    pyautogui.typewrite(char, interval=char_interval)
            else:
                pyautogui.typewrite(text, interval=interval)
            self._log("type", text[:50])
            return True
        except Exception as e:
            self._log("type_FAIL", str(e))
            return False

    def press_key(self, key, presses=1, interval=0.1):
        """Press a single key multiple times."""
        try:
            pyautogui.press(key, presses=presses, interval=interval)
            self._log("press", f"{key} x{presses}")
            return True
        except Exception as e:
            return False

    def hotkey(self, *keys):
        """Press key combination e.g. hotkey('ctrl', 'c')."""
        try:
            pyautogui.hotkey(*keys)
            self._log("hotkey", "+".join(keys))
            return True
        except Exception as e:
            self._log("hotkey_FAIL", str(e))
            return False

    # ── Screenshot ───────────────────────────────────────────────────────────
    def screenshot(self, filename=None):
        """Take a screenshot and return the path."""
        if not pillow_available():
            print("[Cursor] Pillow not installed for screenshots")
            return None
        if filename is None:
            filename = f"okt_cursor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = os.path.join("screenshots", filename)
        os.makedirs("screenshots", exist_ok=True)
        try:
            img = pyautogui.screenshot()
            img.save(path)
            self._log("screenshot", path)
            return path
        except Exception as e:
            self._log("screenshot_FAIL", str(e))
            return None

    # ── Vision-based element control ─────────────────────────────────────────
    def find_and_click(self, description, timeout=15, retries=3):
        """Use vision to find an element by description and click it.
        description examples: 'the Chrome icon', 'the search bar',
                              'the blue Submit button'."""
        if not self.vision:
            print("[Cursor] Vision not available; cannot find element by description")
            return False

        for attempt in range(retries):
            try:
                # find_element takes screenshot internally & returns {"found": bool, "x": int, "y": int}
                result = self.vision.find_element(description)
                if isinstance(result, dict) and result.get("found"):
                    x, y = int(result["x"]), int(result["y"])
                    print(f"[Cursor] Found '{description}' at ({x}, {y})")
                    self.move_to(x, y)
                    time.sleep(0.1)
                    pyautogui.click()
                    self._log("vision_click", f"'{description}' @ ({x},{y})")
                    return True
                else:
                    reason = result.get("reason", "unknown") if isinstance(result, dict) else "no result"
                    print(f"[Cursor] Element '{description}' not found (attempt {attempt+1}): {reason}")
                    time.sleep(1)
            except Exception as e:
                print(f"[Cursor] Vision error: {e}")
                time.sleep(1)

        self._log("vision_click_FAIL", description)
        return False

    def find_and_type(self, description, text, timeout=15):
        """Find an input field by description and type into it."""
        if self.find_and_click(description, timeout=timeout):
            time.sleep(0.2)
            return self.type_text(text)
        return False

    # ── Wait helpers ─────────────────────────────────────────────────────────
    def wait(self, seconds=1.0):
        time.sleep(seconds)

    def wait_and_click(self, x, y, wait_before=0.5):
        time.sleep(wait_before)
        return self.click(x, y)

    # ── Windows management ───────────────────────────────────────────────────
    def activate_window(self, title_contains):
        """Bring a window to front by partial title match."""
        try:
            import pygetwindow as gw
            wins = gw.getWindowsWithTitle(title_contains)
            if wins:
                wins[0].activate()
                self._log("activate_window", title_contains)
                return True
            return False
        except ImportError:
            print("[Cursor] Install pygetwindow for window management: pip install pygetwindow")
            return False
        except Exception as e:
            return False

    # ── Status / report ──────────────────────────────────────────────────────
    def get_status(self):
        pos = self.get_position()
        return {
            "screen": f"{self.screen_w}x{self.screen_h}",
            "cursor_pos": (pos.x, pos.y),
            "vision": self.vision is not None,
            "total_actions": len(self.action_log),
            "last_actions": self.action_log[-5:] if self.action_log else []
        }


# ─── Singleton instance (created on first use, never at import) ──────────────
_cursor = None


def get_cursor():
    """Return the shared OKTIMAS cursor, creating it on first use."""
    global _cursor
    if _cursor is None:
        _cursor = OktimasCursor()
    return _cursor


# ─── Public tool functions (for tool_registry) ───────────────────────────────
def move_cursor(x, y, duration=0.3):
    """Move cursor to coordinates (x, y)."""
    return get_cursor().move_to(int(x), int(y), duration=float(duration))


def click_at(x, y, button="left"):
    """Click at coordinates."""
    return get_cursor().click(int(x), int(y), button=button)


def click_element(description):
    """Find and click an element by text/description using vision.
    Example: click_element('the Settings icon')"""
    return get_cursor().find_and_click(description)


def type_into_element(description, text):
    """Find input field by description and type text into it."""
    return get_cursor().find_and_type(description, text)


def type_text(text):
    """Type text at current cursor position."""
    return get_cursor().type_text(text)


def press_key(key):
    """Press a keyboard key."""
    return get_cursor().press_key(key)


def press_hotkey(keys):
    """Press key combination. keys = 'ctrl+c' or 'ctrl+shift+esc'."""
    parts = [k.strip() for k in keys.split("+")]
    return get_cursor().hotkey(*parts)


def scroll_page(direction="down", amount=3):
    """Scroll page. direction: 'up' or 'down'."""
    return get_cursor().scroll(clicks=int(amount), direction=direction)


def take_screenshot():
    """Take a screenshot and return path."""
    return get_cursor().screenshot()


def drag(from_x, from_y, to_x, to_y):
    """Drag from one point to another."""
    return get_cursor().drag_from_to(int(from_x), int(from_y), int(to_x), int(to_y))


def get_cursor_position():
    """Get current cursor position."""
    pos = get_cursor().get_position()
    return (pos.x, pos.y)


def get_cursor_status():
    """Get OKTIMAS cursor system status."""
    return get_cursor().get_status()


if __name__ == "__main__":
    # Quick self-test
    print("=== OKTIMAS Cursor Self-Test ===")
    s = get_cursor_status()
    print(f"Screen: {s['screen']}")
    print(f"Cursor at: {s['cursor_pos']}")
    print(f"Vision: {s['vision']}")
    print("Self-test passed.")
