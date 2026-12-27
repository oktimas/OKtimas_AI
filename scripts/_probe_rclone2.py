import subprocess, time, os

RCLONE = r"C:\Users\Ibm\AppData\Local\Programs\CloudStoreX\tools\rclone\rclone.exe"
CFG = r"C:\Users\Ibm\AppData\Local\CloudStoreX\rclone.conf"
ROAM = r"C:\Users\Ibm\AppData\Roaming\rclone\rclone.conf"


def run(label, args, timeout=25):
    t0 = time.time()
    try:
        p = subprocess.run([RCLONE] + args, capture_output=True, text=True,
                           timeout=timeout, errors="replace", stdin=subprocess.DEVNULL,
                           creationflags=0x08000000 if os.name == "nt" else 0)
        out = ((p.stdout or "") + (p.stderr or "")).strip()
        print(f"[{label}] rc={p.returncode} {round(time.time()-t0,1)}s :: {out[:400]!r}", flush=True)
    except subprocess.TimeoutExpired:
        print(f"[{label}] TIMEOUT {timeout}s", flush=True)


run("version", ["version"], 30)
run("listremotes-default", ["listremotes"], 25)
run("listremotes-cc", ["--config", CFG, "listremotes"], 25)
run("listremotes-roam", ["--config", ROAM, "listremotes"], 25)

# inspect config header flags without dumping secrets
for path in (CFG, ROAM):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            head = [fh.readline().rstrip() for _ in range(30)]
        flags = [ln for ln in head if ln.startswith("[") or "encrypted" in ln or "type =" in ln]
        print(f"[cfg] {path} :: {flags[:20]}")
    except Exception as exc:
        print(f"[cfg] {path} ERR {exc}")
