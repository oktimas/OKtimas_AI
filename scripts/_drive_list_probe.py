"""List top-level + OKTIMAS_SNAPSHOTS on every drive with per-drive timeout."""
import os
import string
import threading
import time

for ch in string.ascii_uppercase:
    if ch in "ABC":
        continue
    root = f"{ch}:\\"
    result = {}

    def work(root=root, result=result):
        try:
            items = os.listdir(root)
            result["items"] = items[:12]
            snap = os.path.join(root, "OKTIMAS_SNAPSHOTS")
            result["has_snap"] = os.path.isdir(snap)
            if result["has_snap"]:
                try:
                    result["snap_n"] = len(os.listdir(snap))
                except OSError as exc:
                    result["snap_n"] = f"err {exc}"
        except OSError as exc:
            result["err"] = str(exc)

    th = threading.Thread(target=work, daemon=True)
    t0 = time.time()
    th.start()
    th.join(timeout=8)
    if th.is_alive():
        print(f"{ch}: HANG (>8s)", flush=True)
    else:
        print(f"{ch}: {result} ({time.time() - t0:.1f}s)", flush=True)
print("done", flush=True)
