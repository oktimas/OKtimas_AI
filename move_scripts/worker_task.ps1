$ErrorActionPreference = "Stop"
$action = New-ScheduledTaskAction -Execute "C:\Python315\pythonw.exe" -Argument '-X utf8 -u D:\_move_logs\auto_move.py'
$trigger = New-ScheduledTaskTrigger -Once -At ((Get-Date).AddMinutes(1)) -RepetitionInterval (New-TimeSpan -Minutes 10)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName "OQTIMAS_MOVE_WORKER" -Action $action -Trigger $trigger -Settings $settings -User $env:USERNAME -Force | Out-Null
Start-ScheduledTask -TaskName "OQTIMAS_MOVE_WORKER"
Start-Sleep -Seconds 5
Get-ScheduledTask -TaskName "OQTIMAS_MOVE_WORKER" | ForEach-Object { $_.State }
