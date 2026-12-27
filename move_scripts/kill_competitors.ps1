$procs = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'store_500|phase5_keeper|mirror_archive|archive_loop' }
foreach ($p in $procs) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
Write-Output ("killed " + $procs.Count)
