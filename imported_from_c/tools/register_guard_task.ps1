$arg = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "D:\tools\self_guard.ps1" -RunBackup'
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $arg
$trigger = New-ScheduledTaskTrigger -Daily -At 3:00am
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 4) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName "OKTIMAS Self-Guard" -Action $action -Trigger $trigger -Settings $settings -Description "Daily Mega backup + health watchdog for OKTIMAS" -Force |
    Select-Object TaskName, State, @{n = 'NextRun'; e = { (Get-ScheduledTaskInfo $_.TaskName).NextRunTime } } |
    Format-List
