# File: brain/live_screen.py
"""OKTIMAS Live Screen Service — 24/7 live screen viewing daemon.

Single daemon that keeps a continuous live screen stream running for the
whole agent, NOT one-shot screenshots. Any part of OKTIMAS (core, dashboard,
skills, desktop overlay) can call frame() / status() / latest_png_path()
and get the *current* live view of the screen.

Runs standalone: python brain/live_screen.py  (background)
Auto-starts on import inside the agent (so 'agent live screen dekhta hai').

Success signal stored in mem: LIVE_SCREEN_DAEMON_ALIVE.
"""
from __future__ import annotations

import base64
import io
import logging
import os
import threading
import time

_logger = logging.getLogger("oktimas.live_screen")

_LOCK = threading.Lock()
_STATE = {
    "thread": None,
    "stop": None,
    "fps": 0,
    "seq": 0,
    "t0": 0.0,
    "frame": None,      # dict: b64, ts, seq, png_path, size
    "started_by": None,
    "errors": 0,
}

_DEFAULT_FPS = 4          # live "video" rate agent sees
_MAX_FPS = 15
_QUANTUM = 40             # pixel-change threshold to emit new frame
_MAX_W = 1600             # resize width for frames
_PNG_PATH = os.path.join("screenshots", "live_now.png")


def _grab():
    from PIL import ImageGrab
    img = ImageGrab.grab()
    img.thumbnail((_MAX_W, _MAX_W * 10))  # keep aspect
    return img


def _loop(fps: int):
    global _STATE
    delay = 1.0 / max(1, fps)
    stop_evt = _STATE["stop"]
    while not stop_evt.is_set():
        try:
            img = _grab()
            if stop_evt.is_set():
                break
            with _LOCK:
                # A stop() between grab and lock must not publish a stale frame.
                if stop_evt.is_set() or _STATE["stop"] is not stop_evt:
                    break
                prev = _STATE["frame"]
                changed = prev is None
                if prev is not None and prev.get("im") is not None:
                    try:
                        a = prev["im"].tobytes()
                        b = img.tobytes()
                        if len(a) == len(b):
                            step = max(1, len(b) // 20000)
                            diff = sum(1 for i in range(0, len(b), step)
                                       if abs(a[i] - b[i]) > _QUANTUM)
                            changed = diff > 20
                    except Exception:
                        changed = True
                if changed:
                    buf = io.BytesIO()
                    img.save(buf, "JPEG", quality=65)
                    os.makedirs(os.path.dirname(_PNG_PATH), exist_ok=True)
                    img.save(_PNG_PATH)
                    _STATE["frame"] = {
                        "im": img,
                        "b64": base64.b64encode(buf.getvalue()).decode(),
                        "ts": time.time(),
                        "seq": _STATE["seq"] + 1,
                        "png_path": _PNG_PATH,
                        "size": img.size,
                    }
                    _STATE["seq"] += 1
        except Exception:
            with _LOCK:
                _STATE["errors"] += 1
        stop_evt.wait(delay)


def start(fps: int | None = None, started_by: str = "auto") -> dict:
    """Start (or ensure) the 24/7 live screen stream. Idempotent."""
    fps = max(1, min(int(fps or _DEFAULT_FPS), _MAX_FPS))
    with _LOCK:
        th = _STATE["thread"]
        if th and th.is_alive():
            return {"ok": True, "status": "already_running",
                    "fps": _STATE["fps"], "seq": _STATE["seq"],
                    "started_by": _STATE["started_by"]}
        stop = threading.Event()
        _STATE.update({"stop": stop, "fps": fps, "seq": 0, "t0": time.time(),
                       "frame": None, "started_by": started_by, "errors": 0})
        th = threading.Thread(target=_loop, args=(fps,), daemon=True,
                              name="oktimas_live_screen_24x7")
        _STATE["thread"] = th
        th.start()
    _logger.info("Live screen 24x7 started (fps=%s by=%s)", fps, started_by)
    try:
        from brain import memory_layer as ml
        ml.memory_add("LIVE_SCREEN_DAEMON_ALIVE", "1")
    except Exception:
        pass
    return {"ok": True, "status": "started", "fps": fps, "started_by": started_by}


def stop() -> dict:
    with _LOCK:
        if _STATE.get("stop"):
            _STATE["stop"].set()
        _STATE["thread"] = None
        _STATE["frame"] = None
    return {"ok": True, "status": "stopped"}


def status() -> dict:
    with _LOCK:
        th = _STATE.get("thread")
        alive = bool(th and th.is_alive())
        f = _STATE.get("frame") or {}
        return {"ok": True, "running": alive, "fps": _STATE["fps"] if alive else 0,
                "seq": _STATE["seq"], "errors": _STATE["errors"],
                "started_by": _STATE["started_by"],
                "uptime_s": round(time.time() - _STATE["t0"], 1) if alive else 0,
                "last_frame_age_s": round(time.time() - f["ts"], 1) if f.get("ts") else None,
                "frame_size": list(f["size"]) if f.get("size") else None}


def frame() -> dict | None:
    """Latest live frame meta (with base64 JPEG)."""
    with _LOCK:
        f = _STATE.get("frame")
        if not f:
            return None
        return {"b64": f["b64"], "seq": f["seq"], "ts": f["ts"],
                "png_path": f["png_path"], "size": list(f["size"])}


def latest_png_path() -> str | None:
    with _LOCK:
        f = _STATE.get("frame")
        return f["png_path"] if f else None


def ensure_started() -> dict:
    """Agent-side hook: auto-start daemon on first import/use."""
    return start(started_by="ensure_started")


# ---- Auto-start when imported inside agent -------------------------------
try:
    if os.environ.get("OKTIMAS_NO_AUTO_LIVE") != "1":
        threading.Thread(target=lambda: (time.sleep(0.5), start(started_by="import")),
                         daemon=True, name="oktimas_live_autostart").start()
except Exception:
    pass


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    r = start(started_by="cli")
    print("live_screen:", r)
    try:
        while True:
            time.sleep(5)
            print(status())
    except KeyboardInterrupt:
        stop()
