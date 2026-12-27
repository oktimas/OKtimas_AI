$procs = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'store_500|phase5_keeper|mirror_archive|archive_loop' -and $_.CommandLine -notmatch 'precommit_check' }
foreach ($p in $procs) {
  try { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue; Write-Output ("killed " + $p.ProcessId + " " + $p.Name) } catch {}
}
