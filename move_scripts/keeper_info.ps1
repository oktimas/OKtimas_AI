$t = Get-ScheduledTask | Where-Object { $_.TaskName -match 'OQTIMAS_STORE_KEEPER|OKTIMAS Self-Guard' }
foreach ($x in $t) {
  Write-Output ("TASK " + $x.TaskPath + $x.TaskName + " STATE=" + $x.State + " AUTHOR=" + $x.Author)
  foreach ($a in $x.Actions) { Write-Output ("  EXEC=" + $a.Execute + " ARGS=" + $a.Arguments) }
  foreach ($tr in $x.Triggers) { Write-Output ("  TRIGGER=" + $tr.CimClass.CimClassName + " " + $tr.StartBoundary + " rep=" + $tr.Repetition.Interval) }
  $i = Get-ScheduledTaskInfo -TaskName $x.TaskName -TaskPath $x.TaskPath
  Write-Output ("  LASTRUN=" + $i.LastRunTime + " NEXTRUN=" + $i.NextRunTime + " LASTRESULT=" + $i.LastTaskResult)
}
