import subprocess, time, sys, os, pathlib

RCLONE = r"C:\Users\Ibm\AppData\Local\Programs\CloudStoreX\tools\rclone\rclone.exe"
CFGS = [
    r"C:\Users\Ibm\AppData\Local\CloudStoreX\rclone.conf",
    r"C:\Users\Ibm\AppData\Roaming\rclone\rclone.conf",
]

def run(cmd, timeout):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or ""), round(time.time() - t0, 1)
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"")
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        return 124, out, round(time.time() - t0, 1)

for cfg in CFGS:
    if not os.path.exists(cfg):
        print("MISSING config", cfg); continue
    rc, out, dt = run([RCLONE, "--config", cfg, "listremotes"], 25)
    print(f"[listremotes] {os.path.basename(os.path.dirname(cfg))} rc={rc} dt={dt}s")
    print(out.strip()[:800])

# quick copyto test to gdrive10 and gdrive3
tmpf = pathlib.Path(r"C:\Windows\Temp\_rclone_probe.txt")
tmpf.write_text("hello oktimas\n" * 50)
for remote in ["gdrive10:OKTIMAS_PROBE", "gdrive3:OKTIMAS_PROBE", "gdrive5:OKTIMAS_PROBE"]:
    rc, out, dt = run([RCLONE, "--config", CFGS[0], "copyto", str(tmpf), remote + "/probe.txt", "--timeout", "20s", "--contimeout", "10s"], 45)
    print(f"[copyto] {remote} rc={rc} dt={dt}s :: {out.strip()[:300]}")
