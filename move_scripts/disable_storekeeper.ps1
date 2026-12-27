$t = Get-ScheduledTask | Where-Object { $_.TaskName -match 'OQTIMAS_STORE_KEEPER' }
foreach ($x in $t) {
  Disable-ScheduledTask -TaskName $x.TaskName -TaskPath $x.TaskPath | Out-Null
  Write-Output ("disabled " + $x.TaskPath + $x.TaskName + " -> " + (Get-ScheduledTask -TaskName $x.TaskName -TaskPath $x.TaskPath).State)
}
# kill store_500 + move_flat + keeper + mirror
$procs = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'store_500|phase5_keeper|mirror_archive|archive_loop|move_flat' -and $_.CommandLine -notmatch 'precommit_check' }
foreach ($p in $procs) {
  try { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue; Write-Output ("killed " + $p.ProcessId + " " + $p.Name) } catch {}
}
