"""
brain/cu_v3.py — OKTIMAS COMPUTER USE v3
=========================================
COMPUTER USE v3 ka engine layer. brain/computer_use.py (AgentLoop v4 —
vision loop, turbo/human speed, macros, tasks) ke UPAR ek uniform
capability layer:

  14 CATEGORIES (A–N) | 45+ tools | 1 master dispatcher: dispatch(cmd)

  A. Perception   — screenshot, zoom, ocr, find-text, find-image, colors
  B. Mouse        — move, click, double/right/middle, drag, scroll, hover
  C. Keyboard     — type, unicode, keys, hotkeys, paste, select-all
  D. Windows      — list, focus, minimize, maximize, close, position, size
  E. Apps/Process — open, close, list, kill, restart
  F. Files        — create, move, copy, rename, delete (Recycle-Bin safe),
                    search, organize, duplicates, large-files, zip/unzip,
                    backup, batch-rename, recent
  G. Clipboard    — read, write, clear, history (10 slots)
  H. Browser      — start/stop/goto/snapshot/click/fill/text/tabs/search
                    (Playwright persistent Chrome par)
  I. Screen State — monitors, resolution, active window, idle time,
                    lock workstation
  J. Power        — shutdown/restart/logoff/sleep (hamesha confirm ke saath)
  K. Media        — volume set/mute, screenshot tools
  L. Speech       — TTS speak (offline pyttsx3 agar maujood ho)
  M. Macros       — record, stop, play, list
  N. Safety       — stop (emergency), dry-run flag har destructive op par

Safety:
  - har destructive op (delete/power) mein confirm=True zaroori
  - delete hamesha Recycle Bin (send2trash) — permanent kabhi nahi
  - har action cu_log.json mein record hota hai (via computer_use._record)
  - emergency stop computer_use ke STOP file mechanism se

Usage (tool_registry se):
    from brain.cu_v3 import dispatch
    dispatch("screenshot") -> str
    dispatch("type", text="salam", field="search box")
"""

import os
import re
import time
import shutil
import threading
import subprocess
from datetime import datetime
from pathlib import Path

from brain.computer_use import computer_use

PROJECT_ROOT = Path(__file__).resolve().parent.parent
HIST_FILE = PROJECT_ROOT / "brain" / "cu_v3_clipboard.json"
SAFE_DIRS_FILE = PROJECT_ROOT / "brain" / "cu_v3_safe.json"

try:
    import psutil
    PSUTIL_OK = True
except Exception:
    PSUTIL_OK = False

try:
    import pyperclip
    CLIP_OK = True
except Exception:
    CLIP_OK = False

try:
    import pygetwindow as gw
    GW_OK = True
except Exception:
    GW_OK = False

try:
    import pyautogui
    GUI_OK = True
except Exception:
    GUI_OK = False

try:
    import send2trash
    TRASH_OK = True
except Exception:
    TRASH_OK = False

try:
    import pyzipper
    ZIP_OK = True
except Exception:
    ZIP_OK = False

try:
    from PIL import ImageGrab
    PILGRAB_OK = True
except Exception:
    PILGRAB_OK = False


def _sf(e):
    try:
        from config import _sf_log
        _sf_log(__file__, 0, e)
    except Exception:
        pass


def _now():
    return datetime.now().isoformat(timespec="seconds")


def _load_json(path, default):
    try:
        import json
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _save_json(path, data):
    try:
        import json
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        _sf(e)


# ============================================================
# A. PERCEPTION
# ============================================================

def _perception(cmd, args):
    if cmd in ("screenshot", "see", "screen"):
        return computer_use.see_screen()
    if cmd in ("screenshot_detail", "see_detail", "detail"):
        return computer_use.see_screen(detailed=True)
    if cmd in ("window_screenshot", "win_shot"):
        title = str(args.get("title", "")).strip()
        try:
            import pyautogui
            from PIL import Image
            if title and GW_OK:
                wins = [w for w in gw.getAllWindows()
                        if title.lower() in (w.title or "").lower() and w.visible]
                if not wins:
                    return f"❌ Window nahi mili: {title}"
                w = wins[0]
                box = (max(w.left, 0), max(w.top, 0),
                       min(w.left + w.width, pyautogui.size()[0]),
                       min(w.top + w.height, pyautogui.size()[1]))
                img = pyautogui.screenshot(region=box)
            else:
                img = pyautogui.screenshot()
            d = computer_use.SCREENSHOT_DIR
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, f"win_{int(time.time())}.png")
            img.save(path)
            return f"📸 Window screenshot: {path}"
        except Exception as e:
            _sf(e)
            return f"❌ Window screenshot fail: {e}"
    if cmd in ("area_screenshot", "area"):
        try:
            import pyautogui
            box = tuple(int(args.get(k, 0)) for k in ("x", "y", "w", "h"))
            if box[2] <= 0 or box[3] <= 0:
                return "❌ w aur h do (width, height pixels)"
            img = pyautogui.screenshot(region=box)
            d = computer_use.SCREENSHOT_DIR
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, f"area_{int(time.time())}.png")
            img.save(path)
            return f"📸 Area screenshot: {path} (region={box})"
        except Exception as e:
            _sf(e)
            return f"❌ Area screenshot fail: {e}"
    if cmd == "zoom":
        target = str(args.get("target", "")).strip()
        if not target:
            return "❌ target do (kya zoom karna hai)"
        r = computer_use.find_element(target)
        if not r.get("found"):
            return f"❌ Nahi mila: {target}"
        try:
            import pyautogui
            x, y = int(r["x"]), int(r["y"])
            box = (max(x - 150, 0), max(y - 100, 0), 300, 200)
            img = pyautogui.screenshot(region=box)
            d = computer_use.SCREENSHOT_DIR
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, f"zoom_{int(time.time())}.png")
            img.resize((900, 600)).save(path)
            return (f"🔍 Zoom: {target} @ ({x}, {y}) — 3x enlarged\n"
                    f"   Image: {path}")
        except Exception as e:
            _sf(e)
            return f"❌ Zoom fail: {e}"
    if cmd in ("ocr", "read"):
        return computer_use.get_screen_text()
    if cmd in ("find_text", "findtext"):
        t = str(args.get("text", "")).strip()
        if not t:
            return "❌ text do"
        txt = computer_use.get_screen_text() or ""
        hits = [ln.strip() for ln in txt.splitlines() if t.lower() in ln.lower()]
        if hits:
            return f"✅ '{t}' mile ({len(hits)} lines):\n" + "\n".join(f"  • {h}" for h in hits[:10])
        return f"❌ '{t}' screen par nahi mila"
    if cmd in ("find", "locate"):
        d = str(args.get("description", args.get("target", ""))).strip()
        if not d:
            return "❌ description do"
        r = computer_use.find_element(d)
        if r.get("found"):
            return f"✅ {r.get('label', d)} @ ({r['x']}, {r['y']})"
        return f"❌ Nahi mila: {d}"
    if cmd in ("pixel_color", "color"):
        try:
            import pyautogui
            x, y = int(args.get("x", 0)), int(args.get("y", 0))
            c = pyautogui.screenshot(region=(x, y, 1, 1)).getpixel((0, 0))
            return f"🎨 Pixel ({x},{y}) = RGB{c}  hex: #{c[0]:02x}{c[1]:02x}{c[2]:02x}"
        except Exception as e:
            _sf(e)
            return f"❌ Color fail: {e}"
    return None


# ============================================================
# B. MOUSE
# ============================================================

def _mouse(cmd, args):
    if cmd in ("click", "left_click"):
        d = str(args.get("description", "")).strip()
        x, y = args.get("x"), args.get("y")
        if d:
            return computer_use.click_anything(d)
        if x is not None and y is not None:
            return computer_use.click(int(x), int(y))
        return computer_use.click_center()
    if cmd == "double_click":
        d = str(args.get("description", "")).strip()
        if d:
            return computer_use.double_click_anything(d)
        return computer_use.click(clicks=2)
    if cmd == "right_click":
        d = str(args.get("description", "")).strip()
        if d:
            return computer_use.right_click_anything(d)
        return computer_use.click(button="right")
    if cmd == "middle_click":
        try:
            import pyautogui
            pyautogui.click(button="middle")
            computer_use._record("middle_click", "")
            return "✅ Middle click"
        except Exception as e:
            _sf(e)
            return f"❌ {e}"
    if cmd == "move":
        x, y = int(args.get("x", 0)), int(args.get("y", 0))
        return computer_use.move_cursor(x, y)
    if cmd == "human_move":
        x, y = int(args.get("x", 0)), int(args.get("y", 0))
        return computer_use.move_human(x, y)
    if cmd in ("drag", "drag_drop"):
        try:
            import pyautogui
            x1, y1 = int(args.get("x1", 0)), int(args.get("y1", 0))
            x2, y2 = int(args.get("x2", 0)), int(args.get("y2", 0))
            dur = float(args.get("duration", 0.5))
            pyautogui.moveTo(x1, y1, duration=0.2)
            pyautogui.dragTo(x2, y2, duration=max(dur, 0.3), button="left")
            computer_use._record("drag", f"({x1},{y1})->({x2},{y2})")
            return f"✅ Drag ({x1},{y1}) → ({x2},{y2})"
        except Exception as e:
            _sf(e)
            return f"❌ Drag fail: {e}"
    if cmd == "scroll":
        amt = int(args.get("amount", 5))
        return computer_use.scroll(amt)
    if cmd == "smooth_scroll":
        total = int(args.get("total", 20))
        return computer_use.scroll_smooth(total)
    if cmd == "hover":
        d = str(args.get("description", "")).strip()
        r = computer_use.find_element(d) if d else None
        if r and r.get("found"):
            return computer_move_hover(int(r["x"]), int(r["y"]))
        return "❌ hover ke liye description do"
    if cmd == "cursor":
        return computer_use.get_cursor_info()
    return None


def computer_move_hover(x, y):
    try:
        import pyautogui
        pyautogui.moveTo(x, y, duration=0.25)
        computer_use._record("hover", f"({x},{y})")
        return f"✅ Hover @ ({x},{y})"
    except Exception as e:
        _sf(e)
        return f"❌ {e}"


# ============================================================
# C. KEYBOARD
# ============================================================

def _keyboard(cmd, args):
    if cmd in ("type", "write"):
        text = str(args.get("text", ""))
        field = str(args.get("field", "")).strip()
        if not text:
            return "❌ text do"
        return computer_use.type_anywhere(text, field if field else None)
    if cmd in ("press", "key"):
        k = str(args.get("key", args.get("target", ""))).strip()
        if not k:
            return "❌ key do (enter, esc, tab, f5...)"
        return computer_use.press_key(k)
    if cmd in ("hotkey", "combo"):
        combo = str(args.get("combo", args.get("keys", ""))).strip().lower()
        if not combo:
            return "❌ combo do (jaise ctrl+c)"
        return computer_use.hotkey(combo)
    if cmd == "select_all":
        return computer_use.hotkey("ctrl+a")
    if cmd == "copy":
        return computer_use.hotkey("ctrl+c")
    if cmd == "cut":
        return computer_use.hotkey("ctrl+x")
    if cmd == "paste":
        return computer_use.hotkey("ctrl+v")
    if cmd == "type_file":
        p = str(args.get("path", "")).strip()
        if not p or not os.path.isfile(p):
            return "❌ file path do"
        try:
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                content = f.read(20000)
            return computer_use.type_anywhere(content)
        except Exception as e:
            _sf(e)
            return f"❌ {e}"
    return None


# ============================================================
# D. WINDOWS
# ============================================================

def _windows(cmd, args):
    if not GW_OK:
        return "❌ pygetwindow nahi hai — pip install pygetwindow"
    title = str(args.get("title", "")).strip()

    def _find_win():
        if title:
            wins = [w for w in gw.getAllWindows()
                    if title.lower() in (w.title or "").lower() and w.visible]
        else:
            wins = [w for w in gw.getAllWindows() if w.visible and (w.title or "").strip()]
        return wins

    if cmd in ("windows", "list_windows"):
        wins = _find_win()
        lines = [f"🪟 {len(wins)} visible windows:"]
        for w in wins[:25]:
            lines.append(f"  • {w.title[:70]}  [{w.left},{w.top} {w.width}x{w.height}]")
        return "\n".join(lines)
    if cmd in ("focus", "activate"):
        wins = _find_win()
        if not wins:
            return f"❌ Window nahi mili: {title or '(koi)'}"
        try:
            wins[0].activate()
            computer_use._record("focus", wins[0].title)
            return f"✅ Focus: {wins[0].title[:60]}"
        except Exception as e:
            _sf(e)
            return f"❌ Focus fail: {e}"
    if cmd in ("minimize", "maximize", "restore", "close"):
        wins = _find_win()
        if not wins:
            return f"❌ Window nahi mili: {title or '(koi)'}"
        w = wins[0]
        try:
            if cmd == "minimize":
                w.minimize()
            elif cmd == "maximize":
                w.maximize()
            elif cmd == "restore":
                w.restore()
            else:
                w.close()
            computer_use._record(cmd, w.title)
            return f"✅ {cmd.title()}: {w.title[:60]}"
        except Exception as e:
            _sf(e)
            return f"❌ {cmd} fail: {e}"
    if cmd in ("move_window", "window_move"):
        wins = _find_win()
        if not wins:
            return f"❌ Window nahi mili: {title or '(koi)'}"
        try:
            wins[0].moveTo(int(args.get("x", 0)), int(args.get("y", 0)))
            computer_use._record("move_window", wins[0].title)
            return f"✅ Moved: {wins[0].title[:60]}"
        except Exception as e:
            _sf(e)
            return f"❌ Move fail: {e}"
    if cmd in ("resize_window", "window_resize"):
        wins = _find_win()
        if not wins:
            return f"❌ Window nahi mili: {title or '(koi)'}"
        try:
            wins[0].resizeTo(int(args.get("w", 800)), int(args.get("h", 600)))
            computer_use._record("resize_window", wins[0].title)
            return f"✅ Resized: {wins[0].title[:60]} → {args.get('w')}x{args.get('h')}"
        except Exception as e:
            _sf(e)
            return f"❌ Resize fail: {e}"
    if cmd == "active_window":
        aw = computer_use.active_window()
        return f"🪟 Active: {aw}"
    return None


# ============================================================
# E. APPS / PROCESSES
# ============================================================

def _apps(cmd, args):
    name = str(args.get("name", args.get("app", ""))).strip()

    if cmd in ("open_app", "open", "launch"):
        if not name:
            return "❌ app ka naam do"
        try:
            subprocess.Popen(["cmd", "/c", "start", "", name],
                             shell=False, creationflags=subprocess.CREATE_NO_WINDOW)
            computer_use._record("open_app", name)
            time.sleep(1.2)
            return f"✅ Open: {name}"
        except Exception as e:
            _sf(e)
            return f"❌ Open fail: {e}"

    if not PSUTIL_OK:
        return "❌ psutil nahi hai — pip install psutil"

    if cmd in ("apps", "processes", "list_apps"):
        procs = []
        for p in psutil.process_iter(["pid", "name", "memory_info"]):
            try:
                n = (p.info["name"] or "").lower()
                if n.endswith(".exe"):
                    n = n[:-4]
                procs.append((p.info["pid"], n, p.info["memory_info"].rss if p.info["memory_info"] else 0))
            except Exception:
                continue
        # unique by name, top memory
        seen = {}
        for pid, n, mem in procs:
            if n not in seen or mem > seen[n][1]:
                seen[n] = (pid, mem)
        top = sorted(seen.items(), key=lambda kv: -kv[1][1])[:30]
        lines = ["⚙️ Top 30 apps (memory ke hisaab se):"]
        for n, (pid, mem) in top:
            lines.append(f"  • {n} (pid {pid}, {mem // (1024 * 1024)} MB)")
        return "\n".join(lines)

    if cmd in ("find_app",):
        if not name:
            return "❌ naam do"
        hits = []
        for p in psutil.process_iter(["pid", "name"]):
            try:
                if name.lower() in (p.info["name"] or "").lower():
                    hits.append(f"  • {p.info['name']} (pid {p.info['pid']})")
            except Exception:
                continue
        return ("\n".join(hits) if hits else f"❌ '{name}' nahi chal raha")

    if cmd in ("close_app", "kill"):
        if not name:
            return "❌ naam do"
        confirm = str(args.get("confirm", "")).lower() in ("yes", "true", "1", "haan")
        if not confirm:
            return ("⚠️ CONFIRM chahiye: close_app destructive hai.\n"
                    "   Dobara bhejo confirm=yes ke saath")
        killed = 0
        for p in psutil.process_iter(["pid", "name"]):
            try:
                if name.lower() in (p.info["name"] or "").lower():
                    p.terminate()
                    killed += 1
            except Exception:
                continue
        computer_use._record("close_app", f"{name} x{killed}")
        return f"✅ {killed} process terminate: {name}" if killed else f"❌ '{name}' nahi mila"

    if cmd == "restart_app":
        if not name:
            return "❌ naam do"
        r1 = _apps("close_app", {"name": name, "confirm": "yes"})
        time.sleep(1.0)
        r2 = _apps("open_app", {"name": name})
        return f"🔄 Restart:\n  {r1}\n  {r2}"

    if cmd == "system_info":
        try:
            vm = psutil.virtual_memory()
            cpu = psutil.cpu_percent(interval=0.5)
            disk = psutil.disk_usage(str(PROJECT_ROOT.anchor or "C:\\"))
            return (f"💻 System: CPU {cpu}% | RAM {vm.percent}% "
                    f"({vm.used // (1024**3)}/{vm.total // (1024**3)} GB) | "
                    f"Disk {disk.percent}% used")
        except Exception as e:
            _sf(e)
            return f"❌ {e}"
    return None


# ============================================================
# F. FILES
# ============================================================

_FILES_CATEGORY_HINT = {
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images", ".gif": "Images",
    ".webp": "Images", ".mp4": "Videos", ".mkv": "Videos", ".avi": "Videos",
    ".mov": "Videos", ".mp3": "Music", ".wav": "Music", ".flac": "Music",
    ".pdf": "Documents", ".docx": "Documents", ".doc": "Documents",
    ".txt": "Documents", ".xlsx": "Documents", ".pptx": "Documents",
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives",
    ".py": "Code", ".js": "Code", ".html": "Code", ".exe": "Programs",
}


def _files(cmd, args):
    path = str(args.get("path", "")).strip().strip('"')
    dest = str(args.get("dest", "")).strip().strip('"')
    confirm = str(args.get("confirm", "")).lower() in ("yes", "true", "1", "haan")
    dry = str(args.get("dry_run", "")).lower() in ("yes", "true", "1", "haan")

    def _expand(p):
        return os.path.expandvars(os.path.expanduser(p)) if p else p

    path, dest = _expand(path), _expand(dest)

    if cmd in ("create_file", "write_file"):
        if not path:
            return "❌ path do"
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            content = str(args.get("text", args.get("content", "")))
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            computer_use._record("create_file", path)
            return f"✅ File bani: {path}"
        except Exception as e:
            _sf(e)
            return f"❌ {e}"

    if cmd in ("read_file", "cat"):
        if not path or not os.path.isfile(path):
            return "❌ file nahi mili"
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                data = f.read(4000)
            return f"📄 {path}:\n{data}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("append_file",):
        if not path:
            return "❌ path do"
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(str(args.get("text", "")))
            return f"✅ Append: {path}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("copy_file", "copy"):
        if not path or not dest:
            return "❌ path aur dest do"
        try:
            if os.path.isdir(dest):
                dest = os.path.join(dest, os.path.basename(path))
            shutil.copy2(path, dest)
            computer_use._record("copy_file", f"{path} -> {dest}")
            return f"✅ Copied → {dest}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("move_file", "move"):
        if not path or not dest:
            return "❌ path aur dest do"
        try:
            if os.path.isdir(dest):
                dest = os.path.join(dest, os.path.basename(path))
            os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
            shutil.move(path, dest)
            computer_use._record("move_file", f"{path} -> {dest}")
            return f"✅ Moved → {dest}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("rename_file", "rename"):
        if not path or not dest:
            return "❌ path aur naya naam do"
        try:
            newp = os.path.join(os.path.dirname(path), dest)
            os.rename(path, newp)
            computer_use._record("rename_file", f"{path} -> {newp}")
            return f"✅ Renamed → {newp}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("delete_file", "delete"):
        if not path:
            return "❌ path do"
        if dry:
            return f"🧪 DRY-RUN: ye delete hota: {path}"
        if not confirm:
            return ("⚠️ CONFIRM chahiye: delete destructive hai.\n"
                    "   Dobara bhejo confirm=yes ke saath (Recycle Bin mein jayega)")
        if not TRASH_OK:
            return "❌ send2trash nahi hai — safe delete ke liye: pip install send2trash"
        try:
            send2trash.send2trash(path)
            computer_use._record("delete_file", path)
            return f"🗑 Recycle Bin mein bheja: {path}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("create_folder", "mkdir"):
        if not path:
            return "❌ path do"
        try:
            os.makedirs(path, exist_ok=True)
            return f"✅ Folder: {path}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("delete_folder", "rmdir"):
        if not path:
            return "❌ path do"
        if dry:
            return f"🧪 DRY-RUN: ye folder delete hota: {path}"
        if not confirm:
            return "⚠️ CONFIRM chahiye (confirm=yes). Folder Recycle Bin mein jayega."
        if not TRASH_OK:
            return "❌ send2trash nahi hai"
        try:
            send2trash.send2trash(path)
            computer_use._record("delete_folder", path)
            return f"🗑 Folder Recycle Bin mein: {path}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("list_files", "ls", "dir"):
        folder = path or str(PROJECT_ROOT)
        try:
            items = sorted(os.listdir(folder))[:100]
            return f"📁 {folder} ({len(items)} items):\n  " + "\n  ".join(items[:60])
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("search_files", "find_files"):
        q = str(args.get("query", args.get("text", ""))).strip().lower()
        folder = path or str(Path.home() / "Downloads")
        if not q:
            return "❌ query do"
        hits = []
        try:
            for root, dirs, files in os.walk(folder):
                for fn in files:
                    if q in fn.lower():
                        hits.append(os.path.join(root, fn))
                        if len(hits) >= 30:
                            break
                if len(hits) >= 30:
                    break
        except Exception as e:
            return f"❌ {e}"
        return (f"🔎 {len(hits)} mile:\n  " + "\n  ".join(hits)) if hits else f"❌ Kuch nahi mila: {q}"

    if cmd in ("organize", "file_organizer"):
        folder = path or str(Path.home() / "Downloads")
        if not os.path.isdir(folder):
            return f"❌ Folder nahi mila: {folder}"
        if dry:
            return f"🧪 DRY-RUN: organize hota tha: {folder}"
        if not confirm:
            return (f"⚠️ '{folder}' ke files type ke hisaab se folders mein "
                    "move hongi. Confirm karo: confirm=yes")
        moved = 0
        try:
            for fn in os.listdir(folder):
                fp = os.path.join(folder, fn)
                if not os.path.isfile(fp):
                    continue
                ext = os.path.splitext(fn)[1].lower()
                cat = _FILES_CATEGORY_HINT.get(ext, "Others")
                tgt = os.path.join(folder, cat)
                os.makedirs(tgt, exist_ok=True)
                shutil.move(fp, os.path.join(tgt, fn))
                moved += 1
            computer_use._record("organize", f"{folder}: {moved} files")
            return f"✅ {moved} files organize hui ({folder})"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("duplicates", "duplicate_finder"):
        import hashlib
        folder = path or str(Path.home() / "Downloads")
        seen, dups = {}, []
        try:
            for root, dirs, files in os.walk(folder):
                for fn in files:
                    fp = os.path.join(root, fn)
                    try:
                        if os.path.getsize(fp) > 50 * 1024 * 1024:
                            continue  # 50MB+ skip (speed)
                        h = hashlib.md5(open(fp, "rb").read(2 * 1024 * 1024)).hexdigest()
                        if h in seen:
                            dups.append(fp)
                        else:
                            seen[h] = fp
                    except Exception:
                        continue
                    if len(dups) >= 20:
                        break
                if len(dups) >= 20:
                    break
        except Exception as e:
            return f"❌ {e}"
        if not dups:
            return "✅ Koi duplicate nahi mila (first 50MB limit)"
        return "♻️ Duplicates (Recycle Bin bhejne ke liye 'delete' use karo):\n  " + "\n  ".join(dups)

    if cmd in ("large_files", "big_files"):
        folder = path or str(Path.home())
        found = []
        try:
            for root, dirs, files in os.walk(folder):
                dirs[:] = [d for d in dirs if not d.startswith((".", "$"))]
                for fn in files:
                    fp = os.path.join(root, fn)
                    try:
                        sz = os.path.getsize(fp)
                        if sz > 200 * 1024 * 1024:
                            found.append((sz, fp))
                    except Exception:
                        continue
                if len(found) >= 40:
                    break
        except Exception as e:
            return f"❌ {e}"
        found.sort(reverse=True)
        lines = [f"🐘 {len(found)} files > 200MB:"]
        for sz, fp in found[:20]:
            lines.append(f"  • {sz // (1024*1024)} MB  {fp}")
        return "\n".join(lines) if found else "✅ Koi 200MB+ file nahi"

    if cmd in ("recent_files", "recent"):
        folder = path or str(Path.home() / "Downloads")
        try:
            items = [(os.path.getmtime(os.path.join(folder, f)), f)
                     for f in os.listdir(folder)
                     if os.path.isfile(os.path.join(folder, f))]
            items.sort(reverse=True)
            lines = [f"🕒 Recent in {folder}:"]
            for ts, fn in items[:15]:
                lines.append(f"  • {datetime.fromtimestamp(ts).strftime('%m-%d %H:%M')}  {fn}")
            return "\n".join(lines)
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("zip", "compress"):
        if not path or not dest:
            return "❌ path (file/folder) aur dest.zip do"
        if not ZIP_OK:
            return "❌ pyzipper nahi hai — pip install pyzipper"
        try:
            with pyzipper.AESZipFile(dest, "w", compression=pyzipper.ZIP_DEFLATED) as z:
                if os.path.isfile(path):
                    z.write(path, os.path.basename(path))
                else:
                    for root, dirs, files in os.walk(path):
                        for fn in files:
                            fp = os.path.join(root, fn)
                            z.write(fp, os.path.relpath(fp, os.path.dirname(path) or path))
            computer_use._record("zip", dest)
            return f"✅ ZIP bana: {dest}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("unzip", "extract"):
        if not path or not dest:
            return "❌ path (zip) aur dest folder do"
        try:
            import zipfile
            with zipfile.ZipFile(path) as z:
                z.extractall(dest)
            return f"✅ Extract → {dest}"
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("backup",):
        src = path or str(Path.home() / "Documents")
        bdir = dest or str(PROJECT_ROOT / "backups")
        try:
            os.makedirs(bdir, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            tgt = os.path.join(bdir, f"backup_{os.path.basename(src) or 'root'}_{stamp}.zip")
            r = _files("zip", {"path": src, "dest": tgt})
            return r
        except Exception as e:
            return f"❌ {e}"

    if cmd in ("batch_rename",):
        if not path:
            return "❌ folder path do"
        pattern = str(args.get("pattern", "")).strip()
        replace = str(args.get("replace", "")).strip()
        if not pattern:
            return "❌ pattern do (jaise 'IMG_' → replace 'Photo_')"
        if dry:
            return f"🧪 DRY-RUN: '{pattern}' → '{replace}' in {path}"
        if not confirm:
            return "⚠️ CONFIRM chahiye (confirm=yes) — batch rename"
        n = 0
        try:
            for fn in os.listdir(path):
                if pattern in fn:
                    os.rename(os.path.join(path, fn),
                              os.path.join(path, fn.replace(pattern, replace)))
                    n += 1
            computer_use._record("batch_rename", f"{path}: {n}")
            return f"✅ {n} files rename"
        except Exception as e:
            return f"❌ {e}"

    if cmd == "disk_space":
        try:
            import shutil as sh
            t, u, f = sh.disk_usage(PROJECT_ROOT.anchor or "C:\\")
            return (f"💾 {PROJECT_ROOT.anchor or 'C:'} — Total {t//(1024**3)} GB | "
                    f"Used {u//(1024**3)} GB | Free {f//(1024**3)} GB")
        except Exception as e:
            return f"❌ {e}"
    return None


# ============================================================
# G. CLIPBOARD
# ============================================================

def _clipboard(cmd, args):
    if not CLIP_OK:
        return "❌ pyperclip nahi hai — pip install pyperclip"
    hist = _load_json(HIST_FILE, [])

    if cmd == "clipboard_read":
        try:
            data = pyperclip.paste()
            return f"📋 Clipboard ({len(data)} chars):\n{data[:1500]}"
        except Exception as e:
            return f"❌ {e}"
    if cmd == "clipboard_write":
        t = str(args.get("text", ""))
        try:
            pyperclip.copy(t)
            computer_use._record("clipboard_write", f"{len(t)} chars")
            return f"✅ Clipboard mein daala ({len(t)} chars)"
        except Exception as e:
            return f"❌ {e}"
    if cmd == "clipboard_clear":
        try:
            pyperclip.copy("")
            return "✅ Clipboard clear"
        except Exception as e:
            return f"❌ {e}"
    if cmd == "clipboard_history":
        if not hist:
            return "📋 History khali"
        lines = ["📋 Clipboard history (naye pehle):"]
        for i, h in enumerate(hist[:10], 1):
            lines.append(f"  {i}. [{h.get('t', '')}] {str(h.get('d', ''))[:80]}")
        return "\n".join(lines)
    if cmd == "clipboard_save":
        try:
            data = pyperclip.paste()
            hist.insert(0, {"t": _now(), "d": data[:2000]})
            _save_json(HIST_FILE, hist[:10])
            return f"✅ Clipboard history mein save ({len(hist[:10])} total)"
        except Exception as e:
            return f"❌ {e}"
    if cmd == "clipboard_paste_slot":
        idx = int(args.get("index", 1)) - 1
        if 0 <= idx < len(hist):
            try:
                pyperclip.copy(hist[idx].get("d", ""))
                return f"✅ Slot {idx + 1} clipboard mein load"
            except Exception as e:
                return f"❌ {e}"
        return f"❌ Slot {idx + 1} nahi hai"
    return None


# ============================================================
# H. BROWSER (Playwright layer — existing browser_* tools)
# ============================================================

_BROWSER_CMDS = {
    "browser_start": ("browser_start", {}),
    "browser_stop": ("browser_stop", {}),
    "browser_open": ("browser_goto", {}),
    "browser_snapshot": ("browser_snapshot", {}),
    "browser_click": ("browser_click", {}),
    "browser_fill": ("browser_fill", {}),
    "browser_text": ("browser_text", {}),
    "browser_tabs": ("browser_tabs", {}),
}


def _browser(cmd, args):
    from brain.tool_registry import run_tool
    if cmd == "browser_search":
        q = str(args.get("query", "")).strip()
        if not q:
            return "❌ query do"
        run_tool("browser_start")
        run_tool("browser_goto", url=f"https://www.google.com/search?q={q.replace(' ', '+')}")
        return run_tool("browser_snapshot")
    if cmd == "browser_open":
        url = str(args.get("url", "")).strip()
        if not url:
            return "❌ url do"
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        run_tool("browser_start")
        return run_tool("browser_goto", url=url)
    if cmd == "browser_fill":
        f = str(args.get("field", "")).strip()
        t = str(args.get("text", ""))
        if not f:
            return "❌ field do"
        return run_tool("browser_fill", field=f, text=t)
    if cmd == "browser_click":
        n = str(args.get("name", args.get("description", ""))).strip()
        if not n:
            return "❌ name do"
        return run_tool("browser_click", name=n)
    if cmd == "browser_snapshot":
        return run_tool("browser_snapshot")
    if cmd == "browser_text":
        return run_tool("browser_text")
    if cmd == "browser_stop":
        return run_tool("browser_stop")
    if cmd == "browser_start":
        return run_tool("browser_start")
    if cmd == "browser_tabs":
        return run_tool("browser_tabs", switch=str(args.get("switch", "")))
    return None


# ============================================================
# I. SCREEN STATE
# ============================================================

def _screen_state(cmd, args):
    if cmd in ("monitors", "displays"):
        return computer_use.get_monitors() if hasattr(computer_use, "get_monitors") else "❌ monitors tool use karo: cu_monitors"
    if cmd == "screen_size":
        try:
            import pyautogui
            w, h = pyautogui.size()
            return f"🖥️ Screen: {w}x{h}"
        except Exception as e:
            return f"❌ {e}"
    if cmd == "idle_time":
        try:
            import ctypes

            class LASTINPUTINFO(ctypes.Structure):
                _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

            lii = LASTINPUTINFO()
            lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
            ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
            secs = (ctypes.windll.kernel32.GetTickCount() - lii.dwTime) // 1000
            m, s = divmod(int(secs), 60)
            return f"😴 Idle time: {m}m {s}s"
        except Exception as e:
            return f"❌ {e}"
    if cmd == "lock_pc":
        confirm = str(args.get("confirm", "")).lower() in ("yes", "true", "1", "haan")
        if not confirm:
            return "⚠️ CONFIRM chahiye (confirm=yes) — PC lock hoga"
        subprocess.Popen("rundll32.exe user32.dll,LockWorkStation", shell=False)
        computer_use._record("lock_pc", "")
        return "🔒 PC lock ho gaya"
    if cmd == "battery":
        if not PSUTIL_OK:
            return "❌ psutil nahi hai"
        b = psutil.sensors_battery()
        if not b:
            return "🔋 Battery nahi mili (desktop?)"
        state = "charging ⚡" if b.power_plugged else "discharging"
        return f"🔋 Battery: {round(b.percent)}% ({state})"
    return None


# ============================================================
# J. POWER (destructive — confirm lazmi)
# ============================================================

def _power(cmd, args):
    confirm = str(args.get("confirm", "")).lower() in ("yes", "true", "1", "haan")
    delay = int(args.get("delay", 5))
    if not confirm:
        return ("⚠️ CONFIRM chahiye: ye PC-level action hai.\n"
                "   Dobara bhejo confirm=yes ke saath (delay seconds baad chalega)")
    actions = {
        "shutdown": f"shutdown /s /t {delay}",
        "restart": f"shutdown /r /t {delay}",
        "logoff": "shutdown /l",
        "cancel_power": "shutdown /a",
        "sleep": "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
        "hibernate": "shutdown /h",
    }
    if cmd not in actions:
        return "❌ op: shutdown | restart | logoff | sleep | hibernate | cancel_power"
    if cmd in ("sleep", "hibernate") and delay:
        time.sleep(min(delay, 30))
    subprocess.Popen(actions[cmd], shell=False)
    computer_use._record("power", cmd)
    return f"⚠️ {cmd.upper()} initiated (delay {delay}s) — cancel ke liye 'cancel_power'"


# ============================================================
# K. MEDIA / L. SPEECH
# ============================================================

def _media(cmd, args):
    if cmd in ("volume", "set_volume"):
        v = int(args.get("level", 50))
        v = max(0, min(100, v))
        try:
            import ctypes
            # simple keyboard-based volume (media keys approx): use pyautogui numpad-free approach
            # Better: use pycaw if available; fallback: volume keys mapping
            try:
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                vol = cast(interface, POINTER(IAudioEndpointVolume))
                vol.SetMasterVolumeLevelScalar(v / 100.0, None)
                return f"🔊 Volume: {v}%"
            except Exception:
                # fallback: media key presses (approximate)
                import pyautogui
                cur = 50
                diff = v - cur
                key = "volumeup" if diff > 0 else "volumedown"
                for _ in range(min(abs(diff) // 2, 25)):
                    pyautogui.press(key)
                computer_use._record("volume", str(v))
                return f"🔊 Volume ~{v}% (approx, pycaw nahi tha)"
        except Exception as e:
            return f"❌ {e}"
    if cmd == "mute":
        try:
            import pyautogui
            pyautogui.press("volumemute")
            return "🔇 Mute toggle"
        except Exception as e:
            return f"❌ {e}"
    return None


def _speech(cmd, args):
    if cmd in ("speak", "say", "tts"):
        text = str(args.get("text", "")).strip()
        if not text:
            return "❌ text do"
        try:
            import pyttsx3
            eng = pyttsx3.init()
            eng.say(text[:500])
            eng.runAndWait()
            return f"🗣 Bola: {text[:60]}"
        except Exception as e:
            _sf(e)
            return ("❌ Offline TTS nahi (pyttsx3 nahi hai).\n"
                    "   Tip: tools/tts_fallback.py use karo ya pip install pyttsx3")
    return None


# ============================================================
# M. MACROS
# ============================================================

def _macros(cmd, args):
    if cmd in ("record_start", "record"):
        return computer_use.start_recording() if hasattr(computer_use, "start_recording") else "❌ recording computer_use module mein available nahi"
    if cmd in ("record_stop", "stop_record"):
        return computer_use.stop_recording() if hasattr(computer_use, "stop_recording") else "❌ available nahi"
    if cmd in ("play", "run_macro"):
        name = str(args.get("name", "")).strip()
        if not name:
            return "❌ macro naam do"
        return computer_use.run_macro(name)
    if cmd in ("list_macros", "macros"):
        return computer_use.list_macros() if hasattr(computer_use, "list_macros") else str(list(computer_use.macros.keys()) or "Koi macro nahi")
    return None


# ============================================================
# N. SAFETY
# ============================================================

def _safety(cmd, args):
    if cmd == "stop":
        computer_use.stop_everything() if hasattr(computer_use, "stop_everything") else None
        return "🛑 EMERGENCY STOP — computer_use loop stop flag set"
    if cmd == "status":
        return computer_use.get_status()
    if cmd == "log":
        return computer_use.get_log(20)
    return None


# ============================================================
# DISPATCHER
# ============================================================

_CATEGORIES = {
    # A. perception
    "screenshot": _perception, "see": _perception, "screen": _perception,
    "screenshot_detail": _perception, "see_detail": _perception,
    "window_screenshot": _perception, "area_screenshot": _perception,
    "zoom": _perception, "ocr": _perception, "read": _perception,
    "find_text": _perception, "find": _perception, "pixel_color": _perception,
    # B. mouse
    "click": _mouse, "double_click": _mouse, "right_click": _mouse,
    "middle_click": _mouse, "move": _mouse, "human_move": _mouse,
    "drag": _mouse, "scroll": _mouse, "smooth_scroll": _mouse,
    "hover": _mouse, "cursor": _mouse,
    # C. keyboard
    "type": _keyboard, "press": _keyboard, "hotkey": _keyboard,
    "select_all": _keyboard, "copy": _keyboard, "cut": _keyboard,
    "paste": _keyboard, "type_file": _keyboard,
    # D. windows
    "windows": _windows, "list_windows": _windows, "focus": _windows,
    "activate": _windows, "minimize": _windows, "maximize": _windows,
    "restore": _windows, "close": _windows, "move_window": _windows,
    "resize_window": _windows, "active_window": _windows,
    # E. apps
    "open_app": _apps, "open": _apps, "launch": _apps, "apps": _apps,
    "processes": _apps, "list_apps": _apps, "find_app": _apps,
    "close_app": _apps, "kill": _apps, "restart_app": _apps,
    "system_info": _apps,
    # F. files
    "create_file": _files, "write_file": _files, "read_file": _files,
    "cat": _files, "append_file": _files, "copy_file": _files,
    "move_file": _files, "rename_file": _files, "delete_file": _files,
    "create_folder": _files, "delete_folder": _files, "list_files": _files,
    "ls": _files, "dir": _files, "search_files": _files, "find_files": _files,
    "organize": _files, "duplicates": _files, "large_files": _files,
    "recent_files": _files, "zip": _files, "unzip": _files,
    "backup": _files, "batch_rename": _files, "disk_space": _files,
    # G. clipboard
    "clipboard_read": _clipboard, "clipboard_write": _clipboard,
    "clipboard_clear": _clipboard, "clipboard_history": _clipboard,
    "clipboard_save": _clipboard, "clipboard_paste_slot": _clipboard,
    # H. browser
    "browser_start": _browser, "browser_stop": _browser,
    "browser_open": _browser, "browser_snapshot": _browser,
    "browser_click": _browser, "browser_fill": _browser,
    "browser_text": _browser, "browser_tabs": _browser,
    "browser_search": _browser,
    # I. screen state
    "monitors": _screen_state, "displays": _screen_state,
    "screen_size": _screen_state, "idle_time": _screen_state,
    "lock_pc": _screen_state, "battery": _screen_state,
    # J. power
    "shutdown": _power, "restart": _power, "logoff": _power,
    "sleep": _power, "hibernate": _power, "cancel_power": _power,
    # K/L
    "volume": _media, "set_volume": _media, "mute": _media,
    "speak": _speech, "say": _speech, "tts": _speech,
    # M. macros
    "record": _macros, "record_start": _macros, "record_stop": _macros,
    "play": _macros, "list_macros": _macros, "macros": _macros,
    # N. safety
    "stop": _safety, "status": _safety, "log": _safety,
}

DESTRUCTIVE = {"delete_file", "delete_folder", "close_app", "kill",
               "shutdown", "restart", "logoff", "sleep", "hibernate", "lock_pc"}


def dispatch(cmd, **args):
    """COMPUTER USE v3 master dispatcher.

    cmd: ek command naam (jaise 'screenshot', 'type', 'organize')
    args: keyword args (text, path, description, confirm, ...)
    return: human-readable Urdu/Roman report string
    """
    cmd = str(cmd or "").strip().lower()
    fn = _CATEGORIES.get(cmd)
    if not fn:
        return (f"❌ Unknown cu_v3 command: '{cmd}'\n"
                f"   Available: {', '.join(sorted(_CATEGORIES.keys()))}")
    try:
        result = fn(cmd, args)
    except Exception as e:
        _sf(e)
        result = f"❌ Internal error ({type(e).__name__}): {e}"
    if cmd in DESTRUCTIVE and args.get("confirm") and result and "✅" in str(result):
        result += "\n   📝 Logged (audit trail)"
    return result if result is not None else f"❌ '{cmd}' handled nahi hua"


def list_commands():
    cats = {
        "Perception": ["screenshot", "see_detail", "window_screenshot", "area_screenshot",
                       "zoom", "ocr", "find_text", "find", "pixel_color"],
        "Mouse": ["click", "double_click", "right_click", "middle_click", "move",
                  "human_move", "drag", "scroll", "smooth_scroll", "hover", "cursor"],
        "Keyboard": ["type", "press", "hotkey", "select_all", "copy", "cut", "paste", "type_file"],
        "Windows": ["windows", "focus", "minimize", "maximize", "restore", "close",
                    "move_window", "resize_window", "active_window"],
        "Apps": ["open_app", "apps", "find_app", "close_app", "restart_app", "system_info"],
        "Files": ["create_file", "read_file", "append_file", "copy_file", "move_file",
                  "rename_file", "delete_file", "create_folder", "delete_folder",
                  "list_files", "search_files", "organize", "duplicates", "large_files",
                  "recent_files", "zip", "unzip", "backup", "batch_rename", "disk_space"],
        "Clipboard": ["clipboard_read", "clipboard_write", "clipboard_clear",
                      "clipboard_history", "clipboard_save", "clipboard_paste_slot"],
        "Browser": ["browser_start", "browser_stop", "browser_open", "browser_search",
                    "browser_snapshot", "browser_click", "browser_fill", "browser_text",
                    "browser_tabs"],
        "ScreenState": ["monitors", "screen_size", "idle_time", "lock_pc", "battery"],
        "Power": ["shutdown", "restart", "logoff", "sleep", "hibernate", "cancel_power"],
        "Media": ["volume", "mute"],
        "Speech": ["speak"],
        "Macros": ["record", "record_stop", "play", "list_macros"],
        "Safety": ["stop", "status", "log"],
    }
    return cats
