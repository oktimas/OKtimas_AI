"""List running python workers (command line) without touching any cloud drive."""
import subprocess
import sys

out = subprocess.run(
    ["wmic", "process", "where", "name='python.exe'", "get", "processid,commandline", "/format:csv"],
    capture_output=True, text=True, timeout=90,
)
for line in out.stdout.splitlines():
    low = line.lower()
    if "repo_sync_snapshots" in low or "repo_sync_manager" in low:
        print(line.strip()[:260])
