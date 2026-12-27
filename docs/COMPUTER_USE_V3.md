# 🖱️ COMPUTER USE v3 — Full Laptop Control (Implementation Guide)

> **"Aap Sirf Bolo — Laptop Khud Kaam Karega."**

Ye layer `brain/computer_use.py` (Agentic Vision Loop v4) ke **UPAR** bani hai —
ek uniform dispatcher jo 14 categories ke 45+ tools ko ek jagah controls karta hai.

## Files

| File | Kaam |
|---|---|
| `brain/cu_v3.py` | Engine — 14 categories, `dispatch(cmd, **args)` master entry |
| `brain/tool_registry.py` | `cu_v3` tool registered (params: command, kwargs) |
| `brain/master_brain.py` | `_handle_cu_v3()` — Urdu natural-language shortcuts |
| `tests/test_cu_v3.py` | 26 tests (safety, files, clipboard, destructive guards) |
| `tests/test_tool_wiring.py` | Registry wiring test |

## 14 Categories

1. **Perception** — screenshot, see_detail, window_screenshot, area_screenshot, zoom, ocr, find_text, find, pixel_color
2. **Mouse** — click, double_click, right_click, middle_click, move, human_move, drag, scroll, smooth_scroll, hover, cursor
3. **Keyboard** — type, press, hotkey, select_all, copy, cut, paste, type_file
4. **Windows** — windows, focus, minimize, maximize, restore, close, move_window, resize_window, active_window
5. **Apps** — open_app, apps, find_app, close_app, restart_app, system_info
6. **Files** — create_file, read_file, append_file, copy_file, move_file, rename_file, delete_file, create_folder, delete_folder, list_files, search_files, organize, duplicates, large_files, recent_files, zip, unzip, backup, batch_rename, disk_space
7. **Clipboard** — clipboard_read, clipboard_write, clipboard_clear, clipboard_history, clipboard_save, clipboard_paste_slot
8. **Browser** — browser_start/stop/open/search/snapshot/click/fill/text/tabs (Playwright persistent Chrome)
9. **ScreenState** — monitors, screen_size, idle_time, lock_pc, battery
10. **Power** — shutdown, restart, logoff, sleep, hibernate, cancel_power (confirm lazmi)
11. **Media** — volume, mute
12. **Speech** — speak (pyttsx3 offline TTS)
13. **Macros** — record, record_stop, play, list_macros
14. **Safety** — stop (emergency), status, log

## Safety System

- **DESTRUCTIVE set** — delete_file, delete_folder, close_app, kill, shutdown,
  restart, logoff, sleep, hibernate, lock_pc → bina `confirm=yes` reject
- **Delete = Recycle Bin only** (send2trash) — permanent kabhi nahi
- **DRY-RUN mode** — `dry_run=yes` se pehle dekho kya hoga
- **Audit trail** — har action `computer_use._record()` se `brain/cu_log.json` mein
- **Emergency stop** — `dispatch("stop")` vision loop band

## Use Kaise Karein

### 1. Tool registry se
```python
from brain.tool_registry import run_tool
run_tool("cu_v3", command="screen_size")
run_tool("cu_v3", command="organize", kwargs={"path": "C:/Users/…/Downloads", "confirm": True})
run_tool("cu_v3")   # help list
```

### 2. Seedha dispatcher se
```python
from brain.cu_v3 import dispatch
dispatch("screenshot")
dispatch("type", text="salam", field="search box")
dispatch("zip", path="C:/reports", dest="C:/reports.zip")
```

### 3. Urdu natural language (master_brain shortcuts)
- "battery kitni hai" → battery status
- "system info batao" → CPU/RAM/disk
- "downloads saaf karo" → organize Downloads
- "duplicate files dhoondo" → duplicate finder
- "bari files dikhao" → 200MB+ files
- "volume 40 karo" / "mute karo"
- "notepad kholo" / "chrome band karo"
- "clipboard padho" / "clipboard clear"
- "storage kitni hai" → disk space
- "stop" → emergency stop

## Verified

- 316 tests pass (26 naye CU v3 tests included)
- Live check: screen_size ✅ battery ✅ clipboard ✅ help ✅
