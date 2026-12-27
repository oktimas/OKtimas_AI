"""
OKTIMAS UI TREE v1.0 — Windows UI Automation (AANKHEIN layer)
================================================================
Blueprint layer 1: Accessibility tree — buttons/fields ka EXACT naam
+ position, bina vision-guessing ke. Sirf pixels par bharosa kamzor
hota hai; UIA tree ground-truth deta hai.

- get_ui_tree: foreground window ka element tree (LLM context)
- find_ui: naam se elements dhoondo (exact/contains)
- click_ui: element ko UIA se click (Invoke → fallback real click)
- type_ui: Edit/Document field mein text (exact targeting)
- ui_status: foreground window ka quick summary
================================================================
"""
import time
import ctypes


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
    ctypes.windll.user32.SetProcessDPIAware()
except Exception as _e:
    _sf_log(__file__, 0, _e)

_ROOT_CACHE = {"hwnd": 0, "win": None, "ts": 0.0}


def _fg_hwnd():
    try:
        return int(ctypes.windll.user32.GetForegroundWindow())
    except Exception as _e:
        return 0


def _root():
    """Foreground window ka UIA root wrapper (lazy pywinauto import)."""
    hwnd = _fg_hwnd()
    if not hwnd:
        return 0, None
    try:
        from pywinauto import Application
        app = Application(backend="uia").connect(handle=hwnd, timeout=3)
        return hwnd, app.window(handle=hwnd).wrapper_object()
    except Exception as e:
        print(f"[UIA] root: {str(e)[:80]}")
        return hwnd, None


def _root_cached():
    """Root 2 sec tak cache — agent loop me har step par naya connect
    nahi hota (0.5s+ COM connect bachat)."""
    hwnd = _fg_hwnd()
    now = time.time()
    if (hwnd and _ROOT_CACHE["hwnd"] == hwnd
            and now - _ROOT_CACHE["ts"] < 2.0
            and _ROOT_CACHE["win"] is not None):
        return hwnd, _ROOT_CACHE["win"]
    hwnd2, win = _root()
    if win is not None:
        _ROOT_CACHE.update(hwnd=hwnd2, win=win, ts=now)
    return hwnd2, win


def _safe(call, default=None):
    try:
        return call()
    except Exception as _e:
        return default


def _elem_line(w):
    name = _safe(lambda: w.window_text() or "", "") or ""
    ctype = _safe(lambda: w.element_info.control_type or "", "") or ""
    r = _safe(lambda: w.element_info.rectangle)
    pos = ""
    if r is not None:
        try:
            pos = f" ({r.left},{r.top} {r.right - r.left}x{r.bottom - r.top})"
        except Exception as _e:
            pos = ""
    val = ""
    if ctype in ("Edit", "Document"):
        v = _safe(lambda: w.get_value(), "")
        if v:
            val = f" val={str(v)[:30]!r}"
    return f"[{ctype}] {name[:60]!r}{pos}{val}"


def get_ui_tree(max_depth=4, max_items=90):
    """Foreground window ka accessibility tree — LLM ke liye text."""
    hwnd, win = _root_cached()
    if not hwnd or win is None:
        return "❌ Koi window foreground mein nahi (UIA tree nahi ban sakta)"
    title = _safe(lambda: win.window_text(), "") or ""
    lines = [f"🪟 UI TREE: {title[:70]!r} (hwnd {hwnd})"]
    count = [0]

    def walk(elem, depth):
        if depth > max_depth or count[0] >= max_items:
            return
        for c in (_safe(lambda: elem.children(), []) or []):
            if count[0] >= max_items:
                return
            if not _safe(lambda: c.is_visible(), True):
                continue
            lines.append("  " * depth + _elem_line(c))
            count[0] += 1
            walk(c, depth + 1)

    walk(win, 1)
    if count[0] >= max_items:
        lines.append(f"  ... ({max_items} items ka limit — tree yahin kaata)")
    return "\n".join(lines)


def _find_wrappers(win, name, control_type="", contains=True, limit=10):
    name_l = (name or "").lower().strip()
    ct_l = (control_type or "").lower().strip()
    out = []

    def walk(elem, depth):
        if depth > 9 or len(out) >= limit:
            return
        for c in (_safe(lambda: elem.children(), []) or []):
            if len(out) >= limit:
                return
            ename = _safe(lambda: c.window_text() or "", "") or ""
            ect = (_safe(lambda: c.element_info.control_type or "", "") or "")
            ok = True
            if name_l:
                e = ename.lower()
                ok = (name_l in e) if contains else (name_l == e)
            if ok and ct_l:
                ok = ct_l == ect.lower()
            if ok:
                r = _safe(lambda: c.element_info.rectangle)
                rect = None
                cx = cy = None
                if r is not None:
                    try:
                        rect = [r.left, r.top, r.right, r.bottom]
                        cx = (r.left + r.right) // 2
                        cy = (r.top + r.bottom) // 2
                    except Exception as _e:
                        rect = None
                out.append({"wrapper": c, "name": ename, "type": ect,
                            "rect": rect, "center": [cx, cy]})
            walk(c, depth + 1)

    walk(win, 1)
    return out


def find_ui(name="", control_type="", contains=True, limit=10):
    """Naam se elements dhoondo — list of dicts (wrapper ke bina)."""
    hwnd, win = _root_cached()
    if win is None:
        return []
    return [{k: v for k, v in m.items() if k != "wrapper"}
            for m in _find_wrappers(win, name, control_type, contains, limit)]


def click_ui(name, contains=True):
    """Element ko UIA se click — Invoke pattern → fallback center click."""
    hwnd, win = _root_cached()
    if win is None:
        return "❌ Foreground window nahi mili"
    hits = _find_wrappers(win, name, contains=contains, limit=3)
    if not hits:
        return f"❌ UI element nahi mila: {name!r} — 'ui tree' se naam check karo"
    target = hits[0]["wrapper"]
    label = hits[0]["name"] or name
    rect = hits[0]["rect"]
    _safe(lambda: target.set_focus())
    try:
        target.invoke()
        return f"✅ UI-click (Invoke): {label[:50]!r}"
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    if rect:
        try:
            cx = (rect[0] + rect[2]) // 2
            cy = (rect[1] + rect[3]) // 2
            import pyautogui
            pyautogui.click(cx, cy)
            return f"✅ UI-click (center {cx},{cy}): {label[:50]!r}"
        except Exception as e:
            return f"❌ Click fail: {e}"
    return "❌ Element ka position nahi mila"


def type_ui(name, text, contains=True):
    """Edit field dhoondh kar text daalo — exact targeting, no vision."""
    hwnd, win = _root_cached()
    if win is None:
        return "❌ Foreground window nahi mili"
    hits = _find_wrappers(win, name, contains=contains, limit=3)
    if not hits:
        return f"❌ Field nahi mila: {name!r} — 'ui tree' se naam check karo"
    target = hits[0]["wrapper"]
    _safe(lambda: target.set_focus())
    try:
        target.set_edit_text(str(text))
        return f"✅ UI-type {hits[0]['name'][:40]!r}: {str(text)[:40]!r}"
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        target.type_keys(str(text), with_spaces=True)
        return f"✅ UI-type (keys) {hits[0]['name'][:40]!r}: {str(text)[:40]!r}"
    except Exception as _e:
        return "❌ Type fail — field editable nahi lagti"


def ui_status():
    """Foreground window + visible element count ka quick summary."""
    u = ctypes.windll.user32
    hwnd = _fg_hwnd()
    if not hwnd:
        return "❌ Koi foreground window nahi"
    n = u.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    u.GetWindowTextW(hwnd, buf, n + 1)
    _, win = _root_cached()
    cnt = len(_find_wrappers(win, "", limit=250)) if win is not None else 0
    return (f"🪟 Foreground: {buf.value!r}\n"
            f"   ~{cnt} visible elements ('ui tree' se poora structure)")
