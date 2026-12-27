import os, subprocess, sys, time

LOG = "D:/_move_logs/write_probe.log"
TEST = "T:/OKTIMAS_FROM_CD/D/AGENT_ARCHIVES/_wtest.tmp"
SRC = "D:/AGENT_ARCHIVES"
DST = "T:/OKTIMAS_FROM_CD/D/AGENT_ARCHIVES"
DONE_FLAG = "D:/_move_logs/probe_done.flag"


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))


def move_running():
    try:
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command",
             "(Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -match 'move_flat.py' } | Measure-Object).Count"],
            text=True, timeout=30)
        return out.strip() not in ("", "0")
    except Exception:
        return False


def test_write():
    try:
        with open(TEST, "wb") as f:
            f.write(b"x" * 2048)
        ok = os.path.getsize(TEST) == 2048
        try:
            os.remove(TEST)
        except OSError:
            pass
        return ok
    except Exception as e:
        return False


def main():
    while not os.path.exists(DONE_FLAG):
        if move_running():
            log("move_flat already running; wait")
            time.sleep(120)
            continue
        ok = test_write()
        if ok:
            log("WRITE OK - starting move_flat")
            subprocess.Popen([sys.executable, "move_flat.py", SRC, DST],
                             cwd="D:/_move_logs",
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(30)
            # wait for move_flat to finish
            while move_running():
                time.sleep(60)
            log("move_flat ended; probe stops")
            break
        else:
            log("write still blocked")
        time.sleep(180)


if __name__ == "__main__":
    main()
