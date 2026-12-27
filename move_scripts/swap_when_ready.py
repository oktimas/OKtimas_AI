import json, os, subprocess, time

ST = "D:/_move_logs/tar_state_OKTIMAS_REPOS_168.json"
LOCK = "D:/_move_logs/auto_move.lock"
LOG = "D:/_move_logs/swap.log"


def log(m):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), m))


log("watcher start")
deadline = time.time() + 4 * 3600
while time.time() < deadline:
    try:
        st = json.loads(open(ST, encoding="utf-8").read())
        if st.get("done_repos"):
            break
    except Exception:
        pass
    time.sleep(15)
else:
    log("timeout waiting for 168 batch 1; no swap")
    raise SystemExit(1)

log("168 batch 1 recorded done_repos=%d" % len(st.get("done_repos", [])))
time.sleep(3)
try:
    pid = open(LOCK).read().strip()
except OSError:
    pid = ""
if pid:
    r = subprocess.run(["taskkill", "/F", "/T", "/PID", pid], capture_output=True, text=True)
    log("taskkill %s -> %s" % (pid, (r.stdout or r.stderr).strip()[:120]))
time.sleep(3)
try:
    os.remove(LOCK)
except OSError as e:
    log("lock remove note %s" % e)
subprocess.Popen(["C:/Python315/pythonw.exe", "-X", "utf8", "-u", "D:/_move_logs/auto_move.py"])
time.sleep(3)
log("restarted auto_move (pipe_move mode)")
