Write-Output "=== PID 11208 ==="
$p = Get-CimInstance Win32_Process -Filter "ProcessId=11208" -ErrorAction SilentlyContinue
if ($p) { Write-Output ($p.Name + " | " + $p.CommandLine) } else { Write-Output "not found" }

Write-Output "=== TASKS ACTIONS ==="
$tasks = Get-ScheduledTask | Where-Object { $_.TaskName -match 'OKTIMAS|store_500|phase5|Phase5' }
foreach ($t in $tasks) {
  Write-Output ("TASK: " + $t.TaskPath + $t.TaskName + " STATE=" + $t.State)
  foreach ($a in $t.Actions) {
    Write-Output ("   EXEC=" + $a.Execute + " ARGS=" + $a.Arguments + " WD=" + $a.WorkingDirectory)
  }
}
