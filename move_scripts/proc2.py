import subprocess
ps = r'''
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object {
  "{0} | parent={1} | start={2} | {3} | {4}" -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.ExecutablePath, $_.CommandLine
}
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | ForEach-Object {
  "{0} | parent={1} | start={2} | {3}" -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.CommandLine
}
'''
r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True)
print(r.stdout)
print(r.stderr[:500])
