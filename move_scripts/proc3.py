import subprocess, sys
ps = r'''
$p = Get-CimInstance Win32_Process -Filter "ProcessId=916"
if ($p) { "916: " + $p.Name + " | " + $p.CommandLine }
'''
r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True)
print(r.stdout, r.stderr[:300])
ps2 = r'''
Get-CimInstance Win32_Process | Where-Object { $_.Name -match "cmd|powershell|powershell|wscript|cscript|node" } | ForEach-Object { "{0} | {1} | {2}" -f $_.ProcessId, $_.Name, $_.CommandLine }
'''
r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps2], capture_output=True, text=True)
print(r.stdout[:3000])
