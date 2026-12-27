"""Check snapshot folders across drives (thread-timeout safe) + newest files."""
import os
import string
import threading

for ch in string.ascii_uppercase:
    if ch in "ABCDF":
        continue
    root = f"{ch}:\\"
    res = {}

    def work(root=root, res=res):
        try:
            d = os.path.join(root, "OKTIMAS_SNAPSHOTS")
            if not os.path.isdir(d):
                res["snap"] = 0
                return
            items = [f for f in os.listdir(d) if not f.endswith(".part")]
            parts = [f for f in os.listdir(d) if f.endswith(".part")]
            newest = None
            for f in items + parts:
                try:
                    st = os.stat(os.path.join(d, f))
                    if newest is None or st.st_mtime > newest[1]:
                        newest = (f, st.st_mtime, st.st_size)
                except OSError:
                    pass
            res.update({"snap": len(items), "parts": len(parts), "newest": newest})
        except OSError as exc:
            res["err"] = str(exc)

    th = threading.Thread(target=work, daemon=True)
    th.start()
    th.join(timeout=6)
    if th.is_alive():
        print(f"{ch}: HANG", flush=True)
    else:
        print(f"{ch}: {res}", flush=True)
