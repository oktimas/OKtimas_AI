Disable-ScheduledTask -TaskName "OKTIMAS Archive Mirror" -TaskPath "\" -ErrorAction SilentlyContinue | Out-Null
Disable-ScheduledTask -TaskName "Phase5SoakKeeper" -TaskPath "\OKTIMAS\" -ErrorAction SilentlyContinue | Out-Null
Get-ScheduledTask | Where-Object { $_.TaskName -match 'Archive Mirror|Phase5SoakKeeper' } | ForEach-Object { Write-Output ($_.TaskPath + $_.TaskName + " -> " + $_.State) }
