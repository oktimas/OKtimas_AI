"""Time per-drive existence + free-space probes to find hanging cloud mounts."""
import ctypes
import string
import sys
import threading
import time


def probe(letter):
    root = f"{letter}:\\"
    t0 = time.time()
    try:
        exists = __import__("pathlib").Path(root).exists()
        t1 = time.time() - t0
        avail = ctypes.c_ulonglong(0)
        total = ctypes.c_ulonglong(0)
        free = ctypes.c_ulonglong(0)
        ok = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
            ctypes.c_wchar_p(root), ctypes.byref(avail),
            ctypes.byref(total), ctypes.byref(free))
        print(f"{letter}: exists={exists} ({t1:.1f}s) free_api={ok} "
              f"{avail.value / 1e9:.2f}GB (total {time.time() - t0:.1f}s)", flush=True)
    except Exception as exc:  # noqa: BLE001
        print(f"{letter}: ERROR {exc}", flush=True)


for ch in string.ascii_uppercase:
    if ch in "CD":
        continue
    th = threading.Thread(target=probe, args=(ch,), daemon=True)
    th.start()
    th.join(timeout=8)
    if th.is_alive():
        print(f"{ch}: HANG (>8s)", flush=True)
print("probe done", flush=True)
