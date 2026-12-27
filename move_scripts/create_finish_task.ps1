$action = New-ScheduledTaskAction -Execute "C:\Python315\pythonw.exe" -Argument '-X utf8 -u D:\_move_logs\finish_after_worker.py'
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 15)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -StartWhenAvailable
Register-ScheduledTask -TaskName "OQTIMAS_FINISH" -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
Get-ScheduledTask -TaskName "OQTIMAS_FINISH" | Select-Object TaskName,State | Format-Table -AutoSize
