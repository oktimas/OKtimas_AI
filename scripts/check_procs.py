import subprocess
out = subprocess.run(['tasklist'], capture_output=True, text=True)
for line in out.stdout.splitlines():
    low = line.lower()
    if 'cloud' in low or 'rclone' in low or 'cpx' in low:
        print(line)
