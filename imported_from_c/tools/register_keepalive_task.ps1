$ErrorActionPreference = 'Stop'
$arg = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "D:\tools\oktimas_keepalive.ps1"'
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $arg

$t1 = New-ScheduledTaskTrigger -AtLogOn
$t2 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) `
        -RepetitionInterval (New-TimeSpan -Minutes 10) `
        -RepetitionDuration (New-TimeSpan -Days 3650)

$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 3) `
    -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName 'OKTIMAS KeepAlive' -Action $action `
    -Trigger $t1, $t2 -Settings $settings `
    -Description 'OKTIMAS 24/7 keepalive: restart always_on/dashboard if dead or unhealthy' `
    -Force | Out-Null

$t = Get-ScheduledTask -TaskName 'OKTIMAS KeepAlive'
$i = Get-ScheduledTaskInfo -TaskName 'OKTIMAS KeepAlive'
"Task: $($t.TaskName)  State: $($t.State)  NextRun: $($i.NextRunTime)"
