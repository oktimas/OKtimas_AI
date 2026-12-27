import subprocess, sys
ps = r'''
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object { "$($_.ProcessId) | $([int]($_.WorkingSetSize/1MB))MB | $($_.CommandLine)" }
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | ForEach-Object { "$($_.ProcessId) | $([int]($_.WorkingSetSize/1MB))MB | $($_.CommandLine)" }
'''
r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
