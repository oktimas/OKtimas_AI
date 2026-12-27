$procs = Get-CimInstance Win32_Process -Filter "Name='python.exe'"
foreach ($p in $procs) {
  $cmd = $p.CommandLine
  if ($cmd -match 'store_500|phase5|mirror') {
    $parent = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $p.ParentProcessId) -ErrorAction SilentlyContinue
    Write-Output ("PID=" + $p.ProcessId + " PPID=" + $p.ParentProcessId + " PARENT=" + $parent.Name + " PARENTCMD=" + $parent.CommandLine + " --- CMD=" + $cmd)
  }
}
