try { Stop-ScheduledTask -TaskName "OKTIMAS Archive Mirror" -TaskPath "\" -ErrorAction SilentlyContinue } catch {}
$t = Get-ScheduledTask -TaskName "OKTIMAS Archive Mirror" -TaskPath "\"
Write-Output ("State=" + $t.State)
$p = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'archive_loop|mirror_archive' }
foreach ($x in $p) { Stop-Process -Id $x.ProcessId -Force -ErrorAction SilentlyContinue; Write-Output ("killed " + $x.ProcessId + " " + $x.Name) }
