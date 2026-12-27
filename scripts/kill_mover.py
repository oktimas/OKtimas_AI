import subprocess, os, signal
# find python processes running move_fc_oktimas
out = subprocess.run(['wmic','process','where','name="python.exe"','get','ProcessId,CommandLine'], capture_output=True, text=True)
for line in out.stdout.splitlines():
    if 'move_fc_oktimas' in line:
        parts = line.split()
        pid = parts[-1]
        print('killing', pid, line[:80])
        try:
            os.kill(int(pid), signal.SIGTERM)
        except Exception as e:
            print('err', e)
